import discord,re
from discord import app_commands
t=input("Place your token Here: ").strip()
i=discord.Intents.default();i.message_content=True
b=discord.Client(intents=i);tr=app_commands.CommandTree(b);T={}
@b.event
async def on_ready():
 await tr.sync();print(f"Logged in as {b.user}")
@tr.command(name="create",description="Create disposable webhook")
@app_commands.describe(limit="Max messages",expected_message="Optional template (use {} for variable parts)")
async def c(i:discord.Interaction,limit:app_commands.Range[int,1,50],expected_message:str=None):
 if not(i.user.id==i.guild.owner_id or i.user.guild_permissions.administrator):
  return await i.response.send_message("This is for the Owner, and Administrators only!",ephemeral=True)
 w=await i.channel.create_webhook(name="Disposable");T[w.id]=[limit,0,expected_message]
 v=discord.ui.View();v.add_item(discord.ui.Button(label=i.guild.name,url=f"https://discord.com/channels/{i.guild.id}/{i.channel.id}"))
 try:
  await i.user.send(f"Your new Webhook URL is here with a message limit of {limit}. Do not share this around unless you want to.\n||{w.url}||\n-# This message was sent from:",view=v)
  await i.response.send_message("Check your DMs!",ephemeral=True)
 except:await i.response.send_message("Couldn't DM you. Enable DMs!",ephemeral=True)
@b.event
async def on_message(m):
 if not m.webhook_id or m.webhook_id not in T:return
 l,c,tmpl=T[m.webhook_id]
 if tmpl:
  p='.*?'.join(re.escape(x) for x in tmpl.split('{}'))
  if not re.fullmatch(p,m.content,re.DOTALL):
   try:await m.delete()
   except:pass
   return
 T[m.webhook_id][1]=c=c+1
 if c>l:
  try:await m.delete()
  except:pass
 if c>=l:
  try:await(await b.fetch_webhook(m.webhook_id)).delete()
  except:pass
  T.pop(m.webhook_id,None)
b.run(t)
