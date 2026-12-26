import random

import pytest

from game import Game, Rules


class Clock:
    """Sterowany zegar, dzięki któremu testy nie czekają."""

    def __init__(self):
        self.t = 1000.0

    def __call__(self):
        return self.t


@pytest.fixture
def clock():
    return Clock()


@pytest.fixture
def slides(tmp_path):
    root = tmp_path / "slides"
    for cat, n in {"Koty": 6, "Sery": 6, "Ptaki": 2}.items():
        (root / cat).mkdir(parents=True)
        for i in range(n):
            (root / cat / f"{i}.jpg").write_bytes(b"x")
        (root / cat / "stary.jfif").write_bytes(b"x")
    return root


@pytest.fixture
def game(slides, clock, tmp_path):
    return Game(slides, tmp_path / "session.json", Rules(), clock, random.Random(1))


class Driver:
    """Skróty do prowadzenia rozgrywki w testach."""

    def __init__(self, game, clock):
        self.g, self.clock = game, clock

    def wait(self, seconds, offline=()):
        """Upływ czasu, podczas którego telefony (poza offline) stale się odzywają."""
        while seconds > 0:
            step = min(0.5, seconds)
            self.clock.t += step
            seconds -= step
            for p in list(self.g.players.values()):
                if p.pid not in offline:
                    self.g.heartbeat(p)
            self.g.tick()

    def join(self, *names):
        return [self.g.join(n) for n in names]

    def begin(self, category="Koty"):
        if self.g.phase == "LOBBY":
            self.g.start()
        elif self.g.phase == "DUEL_OVER":
            self.g.next_duel()
        self.g.choose(category)
        self.wait(3)
        assert self.g.phase == "PLAY"

    @property
    def turn(self):
        return self.g.players[self.g.duel.turn]

    @property
    def other(self):
        return self.g.players[self.g.rival(self.g.duel.turn)]

    def good(self, after=4):
        """Dobra odpowiedź po `after` sekundach. Zwraca odpowiadającego."""
        p = self.turn
        self.wait(after)
        self.g.answer(p)
        self.g.judge(True)
        return p

    def lose_turn_player(self):
        """Aktywnemu graczowi kończy się czas. Zwraca (zwycięzca, przegrany)."""
        loser, winner = self.turn, self.other
        self.wait(self.g.duel.time_left[loser.pid] + 0.1)
        assert self.g.phase == "DUEL_OVER"
        return winner, loser


@pytest.fixture
def d(game, clock):
    return Driver(game, clock)
