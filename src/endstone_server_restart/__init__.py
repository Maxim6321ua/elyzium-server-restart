import json
import time
from pathlib import Path

from endstone.command import Command, CommandSender
from .i18n import lang_of, text
from endstone.plugin import Plugin

__all__ = ["ServerRestartPlugin"]

TICKS = 20
DEFAULT_WARNINGS = [1800, 900, 600, 300, 60, 30, 10]


def plural(value: int, one: str, few: str, many: str) -> str:
    number = abs(value) % 100
    if 11 <= number <= 14:
        return many
    number %= 10
    if number == 1:
        return one
    if 2 <= number <= 4:
        return few
    return many


def _en(value: int, word: str) -> str:
    return f"{value} {word}" + ("" if value == 1 else "s")


def left_label(seconds: int, lang: str = "uk") -> str:
    seconds = max(0, int(seconds))
    if lang != "uk":
        if seconds >= 3600:
            hours, rest = divmod(seconds, 3600)
            minutes = rest // 60
            return _en(hours, "hour") + (" " + _en(minutes, "minute") if minutes else "")
        if seconds >= 60:
            return _en(max(1, round(seconds / 60)), "minute")
        return _en(seconds, "second")
    if seconds >= 3600:
        hours, rest = divmod(seconds, 3600)
        minutes = rest // 60
        text = f"{hours} {plural(hours, 'годину', 'години', 'годин')}"
        if minutes:
            text += f" {minutes} {plural(minutes, 'хвилину', 'хвилини', 'хвилин')}"
        return text
    if seconds >= 60:
        minutes = max(1, round(seconds / 60))
        return f"{minutes} {plural(minutes, 'хвилину', 'хвилини', 'хвилин')}"
    return f"{seconds} {plural(seconds, 'секунду', 'секунди', 'секунд')}"


class ServerRestartPlugin(Plugin):
    prefix = "Restart"
    api_version = "0.11"

    commands = {
        "restart": {
            "description": "ely.cmd.restart",
            "usages": ["/restart"],
            "permissions": ["restart.info"],
        }
    }

    permissions = {
        "restart.info": {
            "description": "Дізнатися, через скільки перезапуск",
            "default": True,
        }
    }

    def on_enable(self) -> None:
        self.save_default_config()
        config = self.config
        self.interval = max(1, int(config.get("interval_hours", 8))) * 3600
        raw_warnings = config.get("warnings_seconds", DEFAULT_WARNINGS)
        self.warnings = sorted(
            {int(item) for item in raw_warnings if int(item) > 0},
            reverse=True,
        )
        messages = dict(config.get("messages") or {})
        self.warning_message = str(messages.get("warning", "§e[Перезапуск] §fСервер перезапуститься через §c{left}§f."))
        self.now_message = str(messages.get("now", "§c[Перезапуск] §fСервер перезапускається. Зайдіть через хвилину."))
        self.status_message = str(messages.get("status", "§e[Перезапуск] §fНаступний перезапуск через §c{left}§f."))
        self._state_path = Path(self.data_folder) / "state.json"
        self._restarting = False
        self._next_at = self._resolve_next(time.time())
        self._save_state()
        self._schedule()
        self.get_command("restart").executor = self
        self.logger.info(f"Наступний перезапуск через {left_label(self._next_at - time.time())}.")

    def on_disable(self) -> None:
        self.server.scheduler.cancel_tasks(self)

    def on_command(self, sender: CommandSender, command: Command, args: list[str]) -> bool:
        left = max(0, int(self._next_at - time.time()))
        sender.send_message(self._msg(sender, "status", left))
        return True

    def _resolve_next(self, now: float) -> float:
        stored = self._load_state()
        if stored is None or stored <= now + 5 or stored > now + self.interval + 30:
            return now + self.interval
        return stored

    def _load_state(self) -> float | None:
        try:
            data = json.loads(self._state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        value = data.get("next_restart") if isinstance(data, dict) else None
        if isinstance(value, (int, float)):
            return float(value)
        return None

    def _save_state(self) -> None:
        self._state_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps({"next_restart": self._next_at})
        self._state_path.write_text(payload, encoding="utf-8")

    def _schedule(self) -> None:
        now = time.time()
        until = self._next_at - now
        for offset in self.warnings:
            delay = until - offset
            if delay <= 0:
                continue
            seconds = offset
            self.server.scheduler.run_task(self, lambda seconds=seconds: self._warn(seconds), delay=int(delay * TICKS))
        self.server.scheduler.run_task(self, self._restart, delay=max(1, int(until * TICKS)))

    def _warn(self, seconds: int) -> None:
        if self._restarting:
            return
        self._announce("warning", seconds)

    def _restart(self) -> None:
        if self._restarting:
            return
        self._restarting = True
        self._next_at = time.time() + self.interval
        self._save_state()
        self._announce("now", 0)
        import os, threading
        def _watchdog_exit():
            # Last resort if shutdown hangs. Must be well above a normal save of world and
            # players (many players = several seconds); 10 s could cut the save in half.
            time.sleep(60)
            os._exit(0)
        threading.Thread(target=_watchdog_exit, daemon=True).start()
        self.server.scheduler.run_task(self, self.server.shutdown, delay=TICKS * 2)

    def _msg(self, player, kind: str, seconds: int) -> str:
        """Ukrainian from config.toml [messages]; other languages ely.restart.<kind> ({left} stays a placeholder)."""
        lang = lang_of(player)
        template = {"warning": self.warning_message, "now": self.now_message, "status": self.status_message}[kind]
        if lang != "uk":
            value = text(lang, f"ely.restart.{kind}")
            if value != f"ely.restart.{kind}":
                template = value
        return template.format(left=left_label(seconds, lang))

    def _announce(self, kind: str, seconds: int) -> None:
        for player in self.server.online_players:
            player.send_message(self._msg(player, kind, seconds))
        self.logger.info(self._msg(None, kind, seconds))
