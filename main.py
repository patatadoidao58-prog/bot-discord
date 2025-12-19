import discord
from discord.ext import commands

# ---------- CONFIG ----------
TOKEN = os.getenv("TOKEN")

GUILD_ID = 1451198557540454616
CATEGORY_TICKETS = 1451350786108821555
CANAL_FEEDBACK = 1451584178935300157
CARGO_SUPORTE = 1451349269905805364

IMAGEM_PAINEL = "https://cdn.discordapp.com/attachments/1451698732415582349/1451702103436300471/download_2.jpg?ex=69472270&is=6945d0f0&hm=5d6f2aec9b5aa6692a4ee1a5745d36897ae4cdc71a0db6675f29893c3694239f&"
# ----------------------------

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


# ---------- VIEW PAINEL ----------
class PainelTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="📩 Dúvidas", style=discord.ButtonStyle.primary)
    async def duvidas(self, interaction: discord.Interaction, button: discord.ui.Button):
        await criar_ticket(interaction, "Dúvidas")

    @discord.ui.button(label="⚠️ Reclamações", style=discord.ButtonStyle.danger)
    async def reclamacoes(self, interaction: discord.Interaction, button: discord.ui.Button):
        await criar_ticket(interaction, "Reclamações")


# ---------- VIEW AÇÕES ----------
class AcoesTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="👤 Assumir Ticket", style=discord.ButtonStyle.success)
    async def assumir(self, interaction: discord.Interaction, button: discord.ui.Button):
        if CARGO_SUPORTE not in [r.id for r in interaction.user.roles]:
            return await interaction.response.send_message(
                "❌ Você não é da equipe.", ephemeral=True
            )

        await interaction.channel.send(
            f"👤 Ticket assumido por {interaction.user.mention}"
        )
        await interaction.response.defer()

    @discord.ui.button(label="🔔 Notificar", style=discord.ButtonStyle.secondary)
    async def notificar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.channel.topic:
            await interaction.channel.send(
                f"🔔 <@{interaction.channel.topic}>"
            )
        await interaction.response.defer()

    @discord.ui.button(label="🔒 Fechar Ticket", style=discord.ButtonStyle.danger)
    async def fechar(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            user = await bot.fetch_user(int(interaction.channel.topic))
            await solicitar_feedback(user)
        except:
            pass

        await interaction.channel.delete()


# ---------- CRIAR TICKET ----------
async def criar_ticket(interaction: discord.Interaction, tipo: str):
    guild = interaction.guild
    categoria = guild.get_channel(CATEGORY_TICKETS)
    cargo = guild.get_role(CARGO_SUPORTE)

    canal = await guild.create_text_channel(
        name=f"ticket-{interaction.user.name}",
        category=categoria,
        topic=str(interaction.user.id),
        overwrites={
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            interaction.user: discord.PermissionOverwrite(
                view_channel=True, send_messages=True
            ),
            cargo: discord.PermissionOverwrite(view_channel=True, send_messages=True),
        },
    )

    embed = discord.Embed(
        title="🎫 Ticket Aberto",
        description=(
            f"**Tipo:** {tipo}\n"
            f"**Usuário:** {interaction.user.mention}\n\n"
            "Aguarde um membro da equipe assumir o atendimento."
        ),
        color=discord.Color.from_rgb(17, 17, 17),
    )

    await canal.send(embed=embed, view=AcoesTicket())

    await interaction.response.send_message(
        f"✅ Ticket criado: {canal.mention}", ephemeral=True
    )


# ---------- FEEDBACK (NÃO ALTERADO) ----------
async def solicitar_feedback(user):
    try:
        await user.send(
            "⭐ **Avalie nosso atendimento**\n"
            "Envie uma nota de **1 a 5** com um comentário opcional.\n"
            "Exemplo: `5 Ótimo atendimento!`"
        )
    except:
        pass


@bot.event
async def on_message(message):
    if message.guild is None and message.author != bot.user:
        try:
            nota = int(message.content.split()[0])
            comentario = " ".join(message.content.split()[1:])

            canal = bot.get_channel(CANAL_FEEDBACK)

            embed = discord.Embed(
                title="⭐ Novo Feedback",
                description=f"Nota: **{nota}/5**\nComentário: {comentario}",
                color=discord.Color.gold(),
            )
            embed.set_footer(text=f"Usuário: {message.author}")

            await canal.send(embed=embed)
            await message.author.send("✅ Feedback enviado! Obrigado.")
        except:
            await message.author.send("❌ Envie no formato: `5 comentário`")

    await bot.process_commands(message)


# ---------- COMANDO PAINEL ----------
@bot.command()
@commands.has_permissions(administrator=True)
async def painel(ctx):
    embed = discord.Embed(
        title="Central de Atendimento | Xerecard",
        description=(
            "Após solicitar um atendimento, aguarde um integrante da equipe "
            "responder-lhe. O atendimento é realizado de forma privada, "
            "contudo, somente integrantes da equipe terão acesso ao atendimento.\n\n"
            "Tenha ciência que a nossa equipe não se encontra presente 24 horas por dia, "
            "contudo, nossa equipe se encontra "
            "disponibilizada a atende-lo(a)."
        ),
        color=discord.Color.from_rgb(17, 17, 17),
    )

    embed.set_image(url=IMAGEM_PAINEL)
    embed.set_footer(text="Xerecard ©")

    await ctx.send(embed=embed, view=PainelTicket())


bot.run(TOKEN)
