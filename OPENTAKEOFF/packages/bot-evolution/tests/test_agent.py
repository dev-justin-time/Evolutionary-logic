import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from agent import BaseBot, Genome


def test_bot_train_and_mutate():
    bot = BaseBot("b", "takeoff")
    from agent import Experience
    bot.train([Experience("t", 1, 2, 0.9, True)])
    assert bot.fitness == 0.9
    child = bot.mutate()
    assert child.name == "b_mut"
    assert child.alive is True


def test_genome_crossover():
    g1 = Genome(learning_rate=0.1, model_depth=2)
    g2 = Genome(learning_rate=0.2, model_depth=4)
    g = g1.crossover(g2)
    assert 0.1 <= g.learning_rate <= 0.2
    assert g.model_depth in (2, 4)
