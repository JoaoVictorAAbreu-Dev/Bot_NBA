from __future__ import annotations

import random

import discord
from discord import app_commands
from discord.ext import commands

from src.services.quiz_service import QuizQuestion, pick_quiz_question
from src.utils.formatters import create_embed


class QuizAnswerButton(discord.ui.Button):
    def __init__(self, label: str, index: int, quiz_view: "QuizView") -> None:
        super().__init__(label=label, style=discord.ButtonStyle.primary)
        self.index = index
        self.quiz_view = quiz_view

    async def callback(self, interaction: discord.Interaction) -> None:
        if self.quiz_view.finished:
            await interaction.response.defer()
            return

        self.quiz_view.finished = True
        correct = self.index == self.quiz_view.question.correct_index
        for item in self.quiz_view.children:
            if isinstance(item, discord.ui.Button):
                item.disabled = True
                if item is self:
                    item.style = discord.ButtonStyle.success if correct else discord.ButtonStyle.danger
                elif item.label == self.quiz_view.question.options[self.quiz_view.question.correct_index]:
                    item.style = discord.ButtonStyle.success

        result = "Resposta correta." if correct else f"Resposta errada. Correta: {self.quiz_view.question.options[self.quiz_view.question.correct_index]}"
        embed = create_embed("Quiz NBA", f"{self.quiz_view.question.question}\n\n{result}\n\n{self.quiz_view.question.explanation}")
        await interaction.response.edit_message(embed=embed, view=self.quiz_view)


class QuizView(discord.ui.View):
    def __init__(self, question: QuizQuestion) -> None:
        super().__init__(timeout=60)
        self.question = question
        self.finished = False

        for index, option in enumerate(question.options):
            self.add_item(QuizAnswerButton(option, index, self))


class QuizCommand(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot

    @app_commands.command(name="quiz", description="Cria uma pergunta simples sobre NBA.")
    async def quiz(self, interaction: discord.Interaction) -> None:
        question = pick_quiz_question(random.randint(0, 10_000))
        embed = create_embed("Quiz NBA", question.question)
        view = QuizView(question)
        await interaction.response.send_message(embed=embed, view=view)


async def setup(bot: commands.Bot) -> None:
    await bot.add_cog(QuizCommand(bot))
