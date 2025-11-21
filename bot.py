import discord
from discord.ext import commands
import os
import asyncio
import re
import traceback
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Bot setup
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Helper function to sanitize channel names
def sanitize_channel_name(name):
    """Sanitize a name to be used as a Discord channel name"""
    # Remove special characters, keep only alphanumeric, hyphens, and underscores
    name = re.sub(r'[^a-z0-9\-_]', '', name.lower().replace(' ', '-'))
    # Remove consecutive hyphens
    name = re.sub(r'-+', '-', name)
    # Remove leading/trailing hyphens
    name = name.strip('-')
    # Discord channel names must be 1-100 characters
    if len(name) == 0:
        name = 'ticket'
    elif len(name) > 100:
        name = name[:100]
    return name

# Ticket button view
class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Create Ticket', style=discord.ButtonStyle.primary, emoji='🎫', custom_id='support_ticket_button')
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            if interaction.response.is_done():
                return
            
            await interaction.response.defer(ephemeral=True)
            
            guild = interaction.guild
            user = interaction.user
            
            # Get the ticket category by ID
            category_id = 1439335287674241204
            category = discord.utils.get(guild.categories, id=category_id)
            
            if category is None:
                await interaction.followup.send(
                    'Error: Ticket category not found! Please contact an administrator.',
                    ephemeral=True
                )
                return
            
            # Check bot permissions
            if not guild.me.guild_permissions.manage_channels:
                await interaction.followup.send(
                    'Error: Bot does not have permission to create channels. Please contact an administrator.',
                    ephemeral=True
                )
                return
            
            # Check for existing ticket (check by user ID in channel topic)
            for channel in category.text_channels:
                if channel.topic and str(user.id) in channel.topic:
                    await interaction.followup.send(
                        f'You already have an open ticket: {channel.mention}',
                        ephemeral=True
                    )
                    return
            
            # Create ticket channel with sanitized name
            sanitized_name = sanitize_channel_name(user.name)
            channel_name = f'ticket-{sanitized_name}'
            
            # Ensure unique channel name
            counter = 1
            original_name = channel_name
            while discord.utils.get(category.text_channels, name=channel_name):
                channel_name = f'{original_name}-{counter}'
                counter += 1
            
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
                guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_messages=True)
            }
            
            # Store creator ID in topic for easy tracking
            ticket_channel = await category.create_text_channel(
                channel_name,
                overwrites=overwrites,
                topic=f'Ticket created by {user.name} (ID: {user.id})'
            )
            
            # Send welcome message in ticket
            embed = discord.Embed(
                title='Support Ticket',
                description=f'Hello {user.mention}! A staff member will be with you shortly.\n\nIn the meantime, please specify your issues.',
                color=discord.Color.green()
            )
            # Safely get avatar URL
            avatar_url = user.avatar.url if user.avatar else user.default_avatar.url
            embed.set_footer(text=f'Ticket created by {user.name}', icon_url=avatar_url)
            
            close_view = CloseTicketView()
            await ticket_channel.send(embed=embed, view=close_view)
            
            await interaction.followup.send(
                f'Ticket created! {ticket_channel.mention}',
                ephemeral=True
            )
        except Exception as e:
            import traceback
            print(f"Error creating ticket: {e}")
            traceback.print_exc()
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message(
                        f'An error occurred while creating your ticket. Please try again or contact an administrator.\nError: {str(e)}',
                        ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f'An error occurred while creating your ticket. Please try again or contact an administrator.\nError: {str(e)}',
                        ephemeral=True
                    )
            except Exception as e2:
                print(f"Error sending error message: {e2}")

# Private application modal
class PrivateApplicationModal(discord.ui.Modal, title='Private Application Form'):
    previous_software = discord.ui.TextInput(
        label='1. Previous Software Usage',
        placeholder='Please list any cheats or clients you have used in the past.',
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )
    
    private_rust_tools = discord.ui.TextInput(
        label='2. Experience With Private Rust Tools',
        placeholder='Have you ever used any private or invite-only cheats related to Rust? If so, please provide details.',
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )
    
    references = discord.ui.TextInput(
        label='3. References / Vouches',
        placeholder='If available, include any references or vouches.',
        style=discord.TextStyle.paragraph,
        required=False,
        max_length=1000
    )
    
    morphine_username = discord.ui.TextInput(
        label='4. Morphine Username',
        placeholder='Please provide your Morphine platform username for verification purposes.',
        style=discord.TextStyle.short,
        required=True,
        max_length=100
    )
    
    restrictions_and_current = discord.ui.TextInput(
        label='5. Restrictions & Current Software',
        placeholder='Game bans, HWID bans, and any cheats you are currently using.',
        style=discord.TextStyle.paragraph,
        required=True,
        max_length=1000
    )
    
    async def on_submit(self, interaction: discord.Interaction):
        try:
            await interaction.response.defer(ephemeral=True)
            
            guild = interaction.guild
            user = interaction.user
            
            # Get the ticket category by ID (private applications category)
            category_id = 1439330248234635425
            category = discord.utils.get(guild.categories, id=category_id)
            
            if category is None:
                await interaction.followup.send(
                    'Error: Ticket category not found! Please contact an administrator.',
                    ephemeral=True
                )
                return
            
            # Check bot permissions
            if not guild.me.guild_permissions.manage_channels:
                await interaction.followup.send(
                    'Error: Bot does not have permission to create channels. Please contact an administrator.',
                    ephemeral=True
                )
                return
            
            # Check for existing ticket (check by user ID in channel topic)
            for channel in category.text_channels:
                if channel.topic and str(user.id) in channel.topic:
                    await interaction.followup.send(
                        f'You already have an open ticket: {channel.mention}',
                        ephemeral=True
                    )
                    return
            
            # Create ticket channel with sanitized name
            sanitized_name = sanitize_channel_name(user.name)
            channel_name = f'ticket-{sanitized_name}'
            
            # Ensure unique channel name
            counter = 1
            original_name = channel_name
            while discord.utils.get(category.text_channels, name=channel_name):
                channel_name = f'{original_name}-{counter}'
                counter += 1
            
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                user: discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True),
                guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_messages=True)
            }
            
            # Store creator ID in topic for easy tracking
            ticket_channel = await category.create_text_channel(
                channel_name,
                overwrites=overwrites,
                topic=f'Ticket created by {user.name} (ID: {user.id})'
            )
            
            # Helper function to truncate field values (Discord limit is 1024 chars)
            def truncate_field_value(value, max_length=1024):
                if not value:
                    return 'Not provided'
                if len(value) > max_length:
                    return value[:max_length-3] + '...'
                return value
            
            # Send application with answers in ticket
            embed = discord.Embed(
                title='Private Application',
                description=f'Application submitted by {user.mention}',
                color=discord.Color.green()
            )
            embed.add_field(
                name='1. Previous Software Usage',
                value=truncate_field_value(self.previous_software.value),
                inline=False
            )
            embed.add_field(
                name='2. Experience With Private Rust Tools',
                value=truncate_field_value(self.private_rust_tools.value),
                inline=False
            )
            embed.add_field(
                name='3. References / Vouches',
                value=truncate_field_value(self.references.value),
                inline=False
            )
            embed.add_field(
                name='4. Morphine Username',
                value=truncate_field_value(self.morphine_username.value, 100),
                inline=False
            )
            embed.add_field(
                name='5. Account/HWID Restrictions & Current Software',
                value=truncate_field_value(self.restrictions_and_current.value),
                inline=False
            )
            # Safely get avatar URL
            avatar_url = user.avatar.url if user.avatar else user.default_avatar.url
            embed.set_footer(text=f'Application by {user.name}', icon_url=avatar_url)
            embed.timestamp = discord.utils.utcnow()
            
            close_view = CloseTicketView()
            await ticket_channel.send(embed=embed, view=close_view)
            
            await interaction.followup.send(
                f'Application submitted! Your ticket has been created: {ticket_channel.mention}',
                ephemeral=True
            )
        except Exception as e:
            traceback.print_exc()
            print(f"Error creating ticket: {e}")
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message(
                        f'An error occurred while creating your ticket. Please try again or contact an administrator.\nError: {str(e)}',
                        ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f'An error occurred while creating your ticket. Please try again or contact an administrator.\nError: {str(e)}',
                        ephemeral=True
                    )
            except Exception as e2:
                print(f"Error sending error message: {e2}")

# Private ticket button view (for private applications)
class PrivateTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Create Ticket', style=discord.ButtonStyle.primary, emoji='🎫', custom_id='private_ticket_button')
    async def create_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Show the modal instead of creating ticket directly
        try:
            if interaction.response.is_done():
                return
            
            modal = PrivateApplicationModal()
            await interaction.response.send_modal(modal)
        except Exception as e:
            import traceback
            print(f"Error showing modal: {e}")
            traceback.print_exc()
            try:
                if not interaction.response.is_done():
                    await interaction.response.send_message(
                        f'An error occurred. Please try again.\nError: {str(e)}',
                        ephemeral=True
                    )
                else:
                    await interaction.followup.send(
                        f'An error occurred. Please try again.\nError: {str(e)}',
                        ephemeral=True
                    )
            except Exception as e2:
                print(f"Error sending error message: {e2}")

# Close ticket button view
class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @discord.ui.button(label='Close Ticket', style=discord.ButtonStyle.danger, emoji='🔒', custom_id='close_ticket_button')
    async def close_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        # Check if user has permission (staff or ticket creator)
        channel = interaction.channel
        if not channel.name.startswith('ticket-'):
            await interaction.response.send_message('This is not a ticket channel!', ephemeral=True)
            return
        
        # Get the user who created the ticket from channel topic (more reliable than name matching)
        ticket_creator = None
        if channel.topic:
            # Extract user ID from topic: "Ticket created by Name (ID: 123456789)"
            import re as regex_module
            id_match = regex_module.search(r'ID: (\d+)', channel.topic)
            if id_match:
                creator_id = int(id_match.group(1))
                ticket_creator = interaction.guild.get_member(creator_id)
        
        # Fallback to name matching if topic method fails
        if ticket_creator is None:
            ticket_creator_name = channel.name.replace('ticket-', '').replace('-', ' ')
            for member in interaction.guild.members:
                if member.name.lower() == ticket_creator_name.lower() or member.display_name.lower() == ticket_creator_name.lower():
                    ticket_creator = member
                    break
        
        # Check permissions
        if not (interaction.user.guild_permissions.manage_channels or interaction.user == ticket_creator):
            await interaction.response.send_message('You do not have permission to close this ticket!', ephemeral=True)
            return
        
        try:
            # Disable the button
            button.disabled = True
            await interaction.response.edit_message(view=self)
        except:
            # If we can't edit the message, just acknowledge the interaction
            if not interaction.response.is_done():
                await interaction.response.defer()
        
        # Send closing message
        embed = discord.Embed(
            title='Ticket Closing',
            description=f'This ticket is being closed by {interaction.user.mention}.\nThe channel will be deleted in 5 seconds.',
            color=discord.Color.red()
        )
        await channel.send(embed=embed)
        
        # Delete channel after delay
        try:
            await asyncio.sleep(5)
            await channel.delete()
        except discord.Forbidden:
            await channel.send('⚠️ Error: Bot does not have permission to delete this channel.')
        except Exception as e:
            print(f"Error deleting channel: {e}")
            traceback.print_exc()

@bot.event
async def on_ready():
    print(f'{bot.user} has logged in!')
    print(f'Bot is in {len(bot.guilds)} server(s)')
    await bot.change_presence(activity=discord.Game(name="Support Ticket Bot"))
    # Add persistent view
    bot.add_view(TicketView())
    bot.add_view(PrivateTicketView())
    bot.add_view(CloseTicketView())

@bot.event
async def on_message(message):
    # Ignore messages from bots
    if message.author.bot:
        return
    
    # Process commands
    await bot.process_commands(message)

@bot.command(name='panel', help='Create a ticket panel')
@commands.has_permissions(manage_channels=True)
async def panel(ctx):
    embed = discord.Embed(
        title='Support Ticket',
        description='Open a support ticket and include clear details about your issue to ensure the best assistance.',
        color=discord.Color.blue()
    )
    
    view = TicketView()
    await ctx.send(embed=embed, view=view)
    await ctx.message.delete()

@bot.command(name='privatepanel', help='Create a private applications panel')
@commands.has_permissions(manage_channels=True)
async def privatepanel(ctx):
    embed = discord.Embed(
        title='Private Applications',
        description='If you are interested in applying for Private, please open a ticket.\n\nTo maintain the integrity and quality of our service, we ask that you answer the following questions fully and accurately. Providing clear and honest responses will significantly improve your chances of being approved.',
        color=discord.Color.blue()
    )
    
    view = PrivateTicketView()
    await ctx.send(embed=embed, view=view)
    await ctx.message.delete()

# Run the bot
if __name__ == '__main__':
    token = os.getenv('DISCORD_BOT_TOKEN')
    if not token:
        print("Error: DISCORD_BOT_TOKEN not found in environment variables!")
        print("Please create a .env file with your bot token.")
    else:
        bot.run(token)
