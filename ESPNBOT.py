import discord
import os

from aiohttp import web

async def handle(request):
    return web.Response(text="Bot online 24/7!")

async def start_web_server():
    app = web.Application()
    app.router.add_get('/', handle)
    runner = web.AppRunner(app)
    await runner.setup()
    # Render asigna el puerto mediante la variable PORT
    port = int(os.getenv("PORT", 10000))
    site = web.TCPSite(runner, '0.0.0.0', port)
    await site.start()

from discord.ext import commands
from discord import app_commands

class HaxballBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
    self.loop.create_task(start_web_server())
    await self.tree.sync()
    print(f"Bot conectado con éxito como: {self.user}")

bot = HaxballBot()

# --- MODAL PARA FICHAR ---
class FicharModal(discord.ui.Modal, title="Mercado de Pases - Solicitud de Fichaje"):
    club = discord.ui.TextInput(
        label="Nombre del Club", 
        placeholder="Ej: Boca Juniors", 
        required=True
    )
    monto = discord.ui.TextInput(
        label="Monto Ficticio ($)", 
        placeholder="Ej: 5M USD", 
        required=True
    )
    posicion = discord.ui.TextInput(
        label="Posición", 
        placeholder="Ej: Delantero / Mediocampista / Arquero", 
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        # AVISAR A DISCORD QUE ESTAMOS PROCESANDO (Evita error de tiempo)
        await interaction.response.defer(ephemeral=True)

        CANAL_STAFF_ID = 1537257853910388818 
        
        # Buscar el canal asegurado
        canal_staff = interaction.client.get_channel(CANAL_STAFF_ID)
        if not canal_staff:
            try:
                canal_staff = await interaction.client.fetch_channel(CANAL_STAFF_ID)
            except Exception:
                canal_staff = None

        embed = discord.Embed(
            title="📋 Nueva Solicitud de Fichaje", 
            color=discord.Color.gold()
        )
        embed.add_field(name="Jugador", value=interaction.user.mention, inline=False)
        embed.add_field(name="Club Destino", value=self.club.value, inline=True)
        embed.add_field(name="Monto Ofrecido", value=f"${self.monto.value}", inline=True)
        embed.add_field(name="Posición", value=self.posicion.value, inline=True)

        view = StaffReviewView(jugador=interaction.user, club=self.club.value)
        
        if canal_staff:
            await canal_staff.send(embed=embed, view=view)
            await interaction.followup.send("Tu solicitud de fichaje ha sido enviada al staff para su revisión.", ephemeral=True)
        else:
            await interaction.followup.send("Error: No se pudo encontrar el canal del staff. Verifica el ID configurado.", ephemeral=True)

# --- VISTA DE APROBACIÓN DEL STAFF ---
class StaffReviewView(discord.ui.View):
    def __init__(self, jugador: discord.Member, club: str):
        super().__init__(timeout=None)
        self.jugador = jugador
        self.club = club

    @discord.ui.button(label="Aceptar", style=discord.ButtonStyle.green, custom_id="aceptar_fichaje")
    async def aceptar(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Frenar el timeout de Discord al hacer click
        await interaction.response.defer()

        CANAL_PUBLICO_ID = 1452673332724891823 
        
        canal_publico = interaction.client.get_channel(CANAL_PUBLICO_ID)
        if not canal_publico:
            try:
                canal_publico = await interaction.client.fetch_channel(CANAL_PUBLICO_ID)
            except Exception:
                canal_publico = None

        # Imagen para la gráfica de traspaso
        file = discord.File("imageherewego.jpg", filename="herewegoespn.jpg")

        embed = discord.Embed(
            title="🔴 ¡HERE WE GO!", 
            description=f"¡Oficial! **{self.jugador.mention}** se incorpora oficialmente a las filas de **{self.club}**. ¡Muchos éxitos en esta nueva etapa!", 
            color=discord.Color.red()
        )
        embed.set_image(url="attachment://herewegoespn.jpg")

        if canal_publico:
            await canal_publico.send(embed=embed, file=file)
        
        await interaction.edit_original_response(content=f"✅ Fichaje aprobado por {interaction.user.mention}.", embed=None, view=None)

    @discord.ui.button(label="Rechazar", style=discord.ButtonStyle.red, custom_id="rechazar_fichaje")
    async def rechazar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer()

        try:
            await self.jugador.send(f"Tu propuesta de fichaje con el club **{self.club}** ha sido rechazada por la directiva.")
        except discord.Forbidden:
            pass 
            
        await interaction.edit_original_response(content=f"❌ Fichaje rechazado por {interaction.user.mention}.", embed=None, view=None)

# --- COMANDO /FICHAR ---
@bot.tree.command(name="fichar", description="Envía una propuesta de fichaje a un club.")
async def fichar(interaction: discord.Interaction):
    await interaction.response.send_modal(FicharModal())

# --- MODAL PARA RENUNCIAR ---
class RenunciarModal(discord.ui.Modal, title="Formulario de Renuncia"):
    motivo = discord.ui.TextInput(
        label="Motivo de la renuncia", 
        style=discord.TextStyle.paragraph, 
        placeholder="Indica las razones de tu desvinculación...", 
        required=True
    )

    async def on_submit(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        CANAL_LOGS_ID = 1452673332724891823 
        
        canal = interaction.client.get_channel(CANAL_LOGS_ID)
        if not canal:
            try:
                canal = await interaction.client.fetch_channel(CANAL_LOGS_ID)
            except Exception:
                canal = None
        
        embed = discord.Embed(
            title="🚪 Renuncia Presentada", 
            description=f"El jugador {interaction.user.mention} ha quedado libre tras presentar su renuncia.", 
            color=discord.Color.dark_grey()
        )
        embed.add_field(name="Motivo indicado", value=self.motivo.value, inline=False)

        if canal:
            await canal.send(embed=embed)
        
        await interaction.followup.send("Tu renuncia ha sido procesada correctamente.", ephemeral=True)

# --- COMANDO /RENUNCIAR ---
@bot.tree.command(name="renunciar", description="Presenta tu renuncia e independízate de tu club actual.")
async def renunciar(interaction: discord.Interaction):
    await interaction.response.send_modal(RenunciarModal())

# --- COMANDO /ANUNCIO (SOLO ROLE OWNER) ---
@bot.tree.command(name="anuncio", description="Envía un comunicado oficial a través del bot.")
@app_commands.describe(mensaje="Contenido del mensaje (Soporta formato Markdown)")
async def anuncio(interaction: discord.Interaction, mensaje: str):
    ROL_OWNER_NAME = "ㅤㅤㅤㅤㅤㅤㅤㅤ⌊Owner👑⌉ㅤㅤㅤㅤㅤㅤㅤㅤ" 
    tiene_rol = any(rol.name == ROL_OWNER_NAME for rol in interaction.user.roles)

    if not tiene_rol:
        await interaction.response.send_message("No tienes los permisos necesarios (Rol 'Owner') para ejecutar este comando.", ephemeral=True)
        return

    CANAL_ANUNCIOS_ID = 1448813375579623514 
    
    canal_anuncios = interaction.client.get_channel(CANAL_ANUNCIOS_ID)
    if not canal_anuncios:
        try:
            canal_anuncios = await interaction.client.fetch_channel(CANAL_ANUNCIOS_ID)
        except Exception:
            canal_anuncios = None

    if canal_anuncios:
        embed = discord.Embed(
            title="📢 COMUNICADO OFICIAL", 
            description=mensaje, 
            color=discord.Color.blue()
        )
        embed.set_footer(text="Organización del comite de Espn Haxball")
        
        await canal_anuncios.send(embed=embed)
        await interaction.response.send_message("Anuncio publicado con éxito.", ephemeral=True)
    else:
        await interaction.response.send_message("Error: No se encontró el canal de anuncios especificado.", ephemeral=True)

# El bot va a leer el TOKEN desde las variables de entorno del servidor
TOKEN = os.getenv("DISCORD_TOKEN")
bot.run(TOKEN)

