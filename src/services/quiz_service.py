from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class QuizQuestion:
    question: str
    options: list[str]
    correct_index: int
    explanation: str


QUIZ_BANK: list[QuizQuestion] = [
    QuizQuestion(
        question="Qual jogador é conhecido como 'King James'?",
        options=["Stephen Curry", "LeBron James", "Kevin Durant", "Kawhi Leonard"],
        correct_index=1,
        explanation="O apelido 'King James' pertence a LeBron James.",
    ),
    QuizQuestion(
        question="Quantos jogadores começam em quadra por time no basquete?",
        options=["4", "5", "6", "7"],
        correct_index=1,
        explanation="Cada time começa com 5 jogadores em quadra.",
    ),
    QuizQuestion(
        question="Qual franquia é de Los Angeles?",
        options=["Bulls", "Lakers", "Knicks", "Spurs"],
        correct_index=1,
        explanation="Os Lakers representam Los Angeles.",
    ),
    QuizQuestion(
        question="O que significa NBA?",
        options=["National Basketball Association", "New Basketball Alliance", "North Basketball Arena", "National Ball Association"],
        correct_index=0,
        explanation="NBA significa National Basketball Association.",
    ),
]


def pick_quiz_question(seed: int) -> QuizQuestion:
    return QUIZ_BANK[seed % len(QUIZ_BANK)]
