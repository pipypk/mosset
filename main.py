import discord
from discord import app_commands, ui
from discord.ext import commands
import asyncio
from datetime import datetime

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# Конфигурация
ROLE_REQUEST_CHANNEL_ID = 1413897956389687376  # ID канала для заявок на роли
SUPPLY_CHANNEL_ID = 1413897932985470976  # ID канала для поставок
MENU_CHANNEL_ID = 1413897932985470976  # ID канала где будут меню (можно изменить)
MODERATOR_ROLE_ID = 1402205597138685965  # ID роли модератора

# Роли для поставок
ROLE_CGB3_ID = 1413902823317311670  # ЦГБ №3
ROLE_CGB7_ID = 1412850374401855522  # ЦГБ №7
ROLE_VS_ID = 1405991512084447493  # ВС РФ

# Словарь фракций и соответствующих ролей
FRACTION_ROLES = {
    "Москва-LIVE": "Москва-LIVE",
    "Палата адвокатов": "Палата адвокатов", 
    "ЦГБ 7": "ЦГБ 7",
    "ЦГБ 3": "ЦГБ 3",
    "Прокуратура": "Прокуратура",
    "ГСУ СК": "ГСУ СК",
    "ВС РФ": "ВС РФ",
    "УФСИN": "УФСИН",
    "УФСБ": "УФСБ",
    "УФСВНГ": "УФСВНГ",
    "УГИБДД": "УГИБДД",
    "УВД": "УВД",
    "УФСО": "УФСО"
}

# Форматы ников для должностей
NICKNAME_FORMATS = {
    "Москва-LIVE": {
        "Общий": "ВГТРК | {name}",
        "Директор": "Дир. ВГТРК | {name}",
        "Зам. директора": "Зам. ВГТРК | {name}"
    },
    "Палата адвокатов": {
        "Общий": "Гос.Адвокат | {name}",
        "Председатель": "ППА | {name}",
        "Зам. директора": "ЗППА | {name}"
    },
    "ЦГБ 3": {
        "Общий": "ЦГБ №3 | {name}",
        "Главный врач": "Гл.врач ЦГБ №3 | {name}",
        "Зам. главного врача": "Зам. ЦГБ №3 | {name}"
    },
    "ЦГБ 7": {
        "Общий": "ЦГБ №7 | {name}",
        "Главный врач": "Гл.врач ЦГБ №7 | {name}",
        "Зам. главного врача": "Зам. ЦГБ №7 | {name}"
    },
    "УВД": {
        "Общий": "УВД | {name}",
        "Спецподразделения": "УВД | {name}",
        "Начальник": "Нач. УВД | {name}",
        "Зам. начальника": "Зам. УВД | {name}"
    },
    "УГИБДД": {
        "Общий": "УГИБДД | {name}",
        "Начальник": "Нач. УГИБДД | {name}",
        "Зам. начальника": "Зам. УГИБДД | {name}"
    },
    "УФСВНГ": {
        "Общий": "УФСВНГ | {name}",
        "Спецподразделения": "УФСВНГ | {name}",
        "Начальник": "Нач. УФСВНГ | {name}",
        "Зам. начальника": "Зам. УФСВНГ | {name}"
    },
    "УФСБ": {
        "Общий": "УФСБ | {name}",
        "Спецподразделения": "УФСБ | {name}",
        "Начальник": "Нач. УФСБ | {name}",
        "Зам. начальника": "Зам. УФСБ | {name}"
    },
    "УФСИН": {
        "Общий": "УФСИН | {name}",
        "Спецподразделения": "УФСИН | {name}",
        "Начальник": "Нач. УФСИН | {name}",
        "Зам. начальника": "Зам. УФСИН | {name}"
    },
    "ВС РФ": {
        "Общий": "ВС | {name}",
        "Спецподразделения": "ВС | {name}",
        "Командир": "Ком. ВС | {name}",
        "Зам. командир": "Зам. ВС | {name}"
    },
    "ГСУ СК": {
        "Общий": "СК | {name}",
        "Руководитель": "Рук. ГСУ СК | {name}",
        "Зам. руководителя": "Зам. ГСУ СК | {name}"
    },
    "Прокуратура": {
        "Общий": "{name}"
    }
}

# Счетчики для ID заявок
role_request_counter = 1
supply_request_counter = 1

class RoleRequestForm(ui.Modal, title='Запрос роли'):
    name = ui.TextInput(label='Имя Фамилия', placeholder='Введите ваше имя и фамилию', required=True)
    static = ui.TextInput(label='Статик (6 цифр xxx-xxx)', placeholder='Например: 123-456', required=True, max_length=7)
    fraction = ui.TextInput(label='Ваша фракция', placeholder='Выберите из списка', required=True)
    proof = ui.TextInput(label='Доказательство', placeholder='Ссылка на скриншот удостоверения', required=True)
    position = ui.TextInput(label='Должность', placeholder='Укажите вашу должность', required=False)

    async def on_submit(self, interaction: discord.Interaction):
        global role_request_counter
        
        # Создаем эмбед
        embed = discord.Embed(
            title="Запрос на получение роли",
            color=discord.Color.blue(),
            timestamp=datetime.now()
        )
        embed.add_field(name="Имя Фамилия", value=self.name.value, inline=False)
        embed.add_field(name="Статик", value=self.static.value, inline=False)
        embed.add_field(name="Фракция", value=self.fraction.value, inline=False)
        embed.add_field(name="Доказательство", value=f"[Ссылка]({self.proof.value})", inline=False)
        embed.add_field(name="Должность", value=self.position.value if self.position.value else "Не указана", inline=False)
        embed.set_footer(text=f"ID запроса: {role_request_counter} • {interaction.user.id}")
        
        # Получаем канал для отправки
        channel = bot.get_channel(ROLE_REQUEST_CHANNEL_ID)
        if channel:
            # Отправляем сообщение с пингом модератора
            message = await channel.send(f"<@&{MODERATOR_ROLE_ID}>", embed=embed, view=RoleRequestView(role_request_counter, interaction.user, self.fraction.value, self.position.value, self.name.value))
            
            # Увеличиваем счетчик
            role_request_counter += 1
            
            # Отправляем подтверждение пользователю
            await interaction.response.send_message("✅ Ваша заявка отправлена на рассмотрение!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Ошибка: канал для заявок не найден!", ephemeral=True)

class RoleRequestView(ui.View):
    def __init__(self, request_id, user, fraction, position, name):
        super().__init__(timeout=None)
        self.request_id = request_id
        self.user = user
        self.fraction = fraction
        self.position = position
        self.name = name
    
    @ui.button(label="Одобрить", style=discord.ButtonStyle.success, custom_id="approve_role")
    async def approve(self, interaction: discord.Interaction, button: ui.Button):
        # Проверяем права модератора
        if not any(role.id == MODERATOR_ROLE_ID for role in interaction.user.roles):
            await interaction.response.send_message("❌ У вас нет прав для одобрения заявок!", ephemeral=True)
            return
        
        # Получаем роль фракции
        role_name = FRACTION_ROLES.get(self.fraction)
        if not role_name:
            await interaction.response.send_message("❌ Ошибка: неизвестная фракция!", ephemeral=True)
            return
        
        # Находим роль на сервере
        role = discord.utils.get(interaction.guild.roles, name=role_name)
        if not role:
            await interaction.response.send_message(f"❌ Ошибка: роль '{role_name}' не найдена!", ephemeral=True)
            return
        
        # Выдаем роль пользователю
        member = interaction.guild.get_member(self.user.id)
        if member:
            try:
                await member.add_roles(role)
                
                # Меняем никнейм на основе данных из заявки
                if self.position:
                    # Получаем формат ника для должности
                    nickname_format = NICKNAME_FORMATS.get(self.fraction, {}).get(self.position)
                    if not nickname_format:
                        # Если формат для конкретной должности не найден, используем общий
                        nickname_format = NICKNAME_FORMATS.get(self.fraction, {}).get("Общий")
                else:
                    # Если должность не указана, используем общий формат
                    nickname_format = NICKNAME_FORMATS.get(self.fraction, {}).get("Общий")
                
                if nickname_format:
                    new_nickname = nickname_format.format(name=self.name)
                    
                    # Проверяем длину ника (максимум 32 символа в Discord)
                    if len(new_nickname) > 32:
                        new_nickname = new_nickname[:32]
                        print(f"Ник обрезан до 32 символов: {new_nickname}")
                    
                    try:
                        await member.edit(nick=new_nickname)
                        print(f"✅ Успешно изменен ник для {member.display_name} на {new_nickname}")
                        nickname_status = f"\n📛 Никнейм установлен: {new_nickname}"
                    except discord.Forbidden:
                        print(f"❌ Нет прав для изменения ника пользователю {member.display_name}")
                        nickname_status = "\n⚠️ Не удалось изменить никнейм (нет прав)"
                    except Exception as e:
                        print(f"❌ Ошибка при изменении ника: {e}")
                        nickname_status = f"\n⚠️ Ошибка при изменении ника: {e}"
                else:
                    nickname_status = "\n⚠️ Формат никнейма не найден для этой фракции"
                
                # Обновляем эмбед
                embed = interaction.message.embeds[0]
                embed.color = discord.Color.green()
                embed.title = "✅ Заявка одобрена"
                
                # Добавляем информацию о нике в эмбед
                if len(embed.fields) > 4:
                    embed.set_field_at(4, name="Должность", value=f"{self.position if self.position else 'Не указана'}{nickname_status}", inline=False)
                else:
                    embed.add_field(name="Статус никнейма", value=nickname_status.strip(), inline=False)
                
                await interaction.message.edit(embed=embed, view=None)
                await interaction.response.send_message(f"✅ Роль {role.mention} выдана пользователю {member.mention}!{nickname_status}", ephemeral=True)
                
            except Exception as e:
                await interaction.response.send_message(f"❌ Ошибка при выдаче роли: {e}", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Пользователь не найден на сервере!", ephemeral=True)
    
    @ui.button(label="Отклонить", style=discord.ButtonStyle.danger, custom_id="deny_role")
    async def deny(self, interaction: discord.Interaction, button: ui.Button):
        # Проверяем права модератора
        if not any(role.id == MODERATOR_ROLE_ID for role in interaction.user.roles):
            await interaction.response.send_message("❌ У вас нет прав для отклонения заявок!", ephemeral=True)
            return
        
        # Обновляем эмбед
        embed = interaction.message.embeds[0]
        embed.color = discord.Color.red()
        embed.title = "❌ Заявка отклонена"
        
        await interaction.message.edit(embed=embed, view=None)
        await interaction.response.send_message("✅ Заявка отклонена!", ephemeral=True)

class SupplyRequestForm(ui.Modal, title='Запрос поставки'):
    fraction = ui.TextInput(label='Фракция', placeholder='Укажите вашу фракцию', required=True)
    supply = ui.TextInput(label='Какая поставка требуется', placeholder='Один объект - одна заявка', required=True)
    time = ui.TextInput(label='Время когда требуется поставка', placeholder='Например: 15:00', required=True)

    async def on_submit(self, interaction: discord.Interaction):
        global supply_request_counter
        
        # Создаем эмбед
        embed = discord.Embed(
            title="Запрос на поставку",
            color=discord.Color.blue(),
            timestamp=datetime.now()
        )
        embed.add_field(name="Запрашиваемая организация", value=self.fraction.value, inline=False)
        embed.add_field(name="Требуемая поставка", value=self.supply.value, inline=False)
        embed.add_field(name="Время исполнения поставки", value=self.time.value, inline=False)
        embed.set_footer(text=f"ID запроса: {supply_request_counter}")
        
        # Добавляем изображение
        embed.set_thumbnail(url="https://cdn.discordapp.com/attachments/1366083293153460234/1413863899849031701/Page-1.png")
        
        # Получаем канал для отправки
        channel = bot.get_channel(SUPPLY_CHANNEL_ID)
        if channel:
            # Определяем какую роль пинговать
            ping_role = None
            if self.supply.value in ["МС", "ЗМХ", "ЦМС"]:
                ping_role = f"<@&{ROLE_CGB3_ID}>"
            elif self.supply.value in ["ГСМО", "ЗМХ", "ЦМС"]:
                ping_role = f"<@&{ROLE_CGB7_ID}>"
            elif self.supply.value in ["РЛС", "ВС", "Об7"]:
                ping_role = f"<@&{ROLE_VS_ID}>"
            
            # Отправляем сообщение
            message = await channel.send(
                f"{ping_role if ping_role else ''} Запрос на поставку от {interaction.user.mention}",
                embed=embed,
                view=SupplyRequestView(supply_request_counter, self.supply.value)
            )
            
            # Создаем ветку
            thread = await message.create_thread(name=f"Обратная связь по поставке #{supply_request_counter}")
            
            # Увеличиваем счетчик
            supply_request_counter += 1
            
            # Отправляем подтверждение пользователю
            await interaction.response.send_message(f"✅ Ваш запрос на поставку отправлен! ID запроса: {supply_request_counter-1}", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Ошибка: канал для поставок не найден!", ephemeral=True)

class SupplyRequestView(ui.View):
    def __init__(self, request_id, supply_type):
        super().__init__(timeout=None)
        self.request_id = request_id
        self.supply_type = supply_type
    
    @ui.button(label="⏰ В процессе", style=discord.ButtonStyle.secondary, custom_id="supply_in_progress")
    async def in_progress(self, interaction: discord.Interaction, button: ui.Button):
        await self.update_status(interaction, "⏰ В процессе доставки", discord.Color.blue())
    
    @ui.button(label="✅ Доставлено", style=discord.ButtonStyle.success, custom_id="supply_delivered")
    async def delivered(self, interaction: discord.Interaction, button: ui.Button):
        await self.update_status(interaction, "✅ Доставлено", discord.Color.green())
    
    @ui.button(label="❌ Отказано", style=discord.ButtonStyle.danger, custom_id="supply_denied")
    async def denied(self, interaction: discord.Interaction, button: ui.Button):
        await self.update_status(interaction, "❌ Отказано", discord.Color.red())
    
    @ui.button(label="📵 Не вышли", style=discord.ButtonStyle.secondary, custom_id="supply_no_contact")
    async def no_contact(self, interaction: discord.Interaction, button: ui.Button):
        await self.update_status(interaction, "📵 Не вышли на связь", discord.Color.dark_gray())
    
    @ui.button(label="⛔ Не довезли", style=discord.ButtonStyle.danger, custom_id="supply_not_delivered")
    async def not_delivered(self, interaction: discord.Interaction, button: ui.Button):
        await self.update_status(interaction, "⛔ Не довезли (Отбили крайм)", discord.Color.dark_red())
    
    async def update_status(self, interaction: discord.Interaction, status: str, color: discord.Color):
        # Проверяем права в зависимости от типа поставки
        has_permission = False
        
        if self.supply_type in ["МС", "ЗМХ", "ЦМС"]:
            has_permission = any(role.id == ROLE_CGB3_ID for role in interaction.user.roles)
        elif self.supply_type in ["ГСМО", "ЗМХ", "ЦМС"]:
            has_permission = any(role.id == ROLE_CGB7_ID for role in interaction.user.roles)
        elif self.supply_type in ["РЛС", "ВС", "Об7"]:
            has_permission = any(role.id == ROLE_VS_ID for role in interaction.user.roles)
        
        if not has_permission:
            await interaction.response.send_message("❌ У вас нет прав для изменения статуса этой поставки!", ephemeral=True)
            return
        
        # Обновляем эмбед
        embed = interaction.message.embeds[0]
        embed.color = color
        embed.set_field_at(1, name="Требуемая поставка", value=f"{self.supply_type} - {status}", inline=False)
        
        await interaction.message.edit(embed=embed)
        await interaction.response.send_message(f"✅ Статус обновлен: {status}", ephemeral=True)

class RoleMenuView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @ui.button(label="Запросить роль", style=discord.ButtonStyle.primary, custom_id="request_role")
    async def request_role(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(RoleRequestForm())

class SupplyMenuView(ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    
    @ui.button(label="Оставить запрос", style=discord.ButtonStyle.primary, custom_id="create_supply_request")
    async def create_request(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(SupplyRequestForm())

@bot.event
async def on_ready():
    print(f'Бот {bot.user} запущен!')
    try:
        synced = await bot.tree.sync()
        print(f"Синхронизировано {len(synced)} команд")
        
        # Добавляем персистентные вьюшки
        bot.add_view(RoleMenuView())
        bot.add_view(SupplyMenuView())
        bot.add_view(RoleRequestView(0, None, "", "", ""))
        bot.add_view(SupplyRequestView(0, ""))
        
    except Exception as e:
        print(f"Ошибка синхронизации: {e}")

@bot.tree.command(name="вызвать_меню", description="Вызвать меню")
@app_commands.describe(тип="Тип меню")
@app_commands.choices(тип=[
    app_commands.Choice(name="запрос роли", value="role"),
    app_commands.Choice(name="поставки", value="supply")
])
async def call_menu(interaction: discord.Interaction, тип: app_commands.Choice[str]):
    # Сначала отвечаем, чтобы избежать ошибки Unknown interaction
    await interaction.response.send_message("🔄 Создаю меню...", ephemeral=True)
    
    # Получаем канал для отправки меню
    channel = bot.get_channel(MENU_CHANNEL_ID)
    if not channel:
        await interaction.edit_original_response(content="❌ Ошибка: канал для меню не найден!")
        return
    
    if тип.value == "role":
        # Создаем эмбед для меню ролей
        embed = discord.Embed(
            title="🎭 Запрос роли",
            description="Нажмите кнопку ниже чтобы подать заявку на получение роли",
            color=discord.Color.blue()
        )
        embed.add_field(
            name="Требования:",
            value="• Имя и Фамилия\n• Статик (6 цифр xxx-xxx)\n• Фракция\n• Доказательство (скрин удостоверения)\n• Должность (если применимо)",
            inline=False
        )
        # Отправляем меню в канал для всех
        await channel.send(embed=embed, view=RoleMenuView())
        await interaction.edit_original_response(content="✅ Меню запроса роли создано!")
        
    elif тип.value == "supply":
        # Создаем эмбед для меню поставок
        embed = discord.Embed(
            title="📦 Система поставок",
            description="Нажмите кнопку ниже чтобы оставить запрос на поставку",
            color=discord.Color.gold()
        )
        embed.add_field(
            name="Важная информация!",
            value="• Не более 2 объектов в день от одной фракции\n• Обязательно 5+ человек на поставке\n• Третьи объекты обсуждаются индивидуально",
            inline=False
        )
        embed.add_field(
            name="Статусы:",
            value="⏰ - В процессе\n❌ - Отказано\n✅ - Доставлено\n📵 - Не вышли\n⛔ - Не довезли",
            inline=False
        )
        embed.add_field(
            name="Ответственные:",
            value="**ЦГБ №3**: МС, ЗМХ, ЦМС\n**ЦГБ №7**: ГСМО, ЗМХ, ЦМС\n**ВС РФ**: РЛС, ВС, Об7",
            inline=False
        )
        # Отправляем меню в канал для всех
        await channel.send(embed=embed, view=SupplyMenuView())
        await interaction.edit_original_response(content="✅ Меню поставок создано!")

# Запуск бота
# bot.run('__MTQxMzg5NzczMDY3MzIxMzU3MQ.GPMGgs.qWNeISUf0KwRvD6mS1TUYlOp4Yl-PHHDvNlNXc')