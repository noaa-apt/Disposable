import discord,re,time
from collections import deque
from discord import app_commands
raw=input("Place your token Here: ").strip();t=raw
try:
 with open(raw,"r",encoding="utf-8") as f:
  content=f.read().strip()
  if content:t=content
except:pass
i=discord.Intents.default();i.message_content=True
b=discord.Client(intents=i);tr=app_commands.CommandTree(b);T={}
@b.event
async def on_ready():
 await tr.sync();print(f"Logged in as {b.user}")
@tr.command(name="create",description="Create disposable webhook")
@app_commands.describe(limit="Max messages",expected_message="Optional template (use {} for variable parts)",rate_limit_protection="Rate limit protection? (prevents spam patterns)")
@app_commands.choices(rate_limit_protection=[app_commands.Choice(name="Yes",value="yes"),app_commands.Choice(name="No",value="no")])
async def c(i:discord.Interaction,limit:app_commands.Range[int,1,50],expected_message:str=None,rate_limit_protection:str="no"):
 if not(i.user.id==i.guild.owner_id or i.user.guild_permissions.administrator):
  return await i.response.send_message("This is for the Owner, and Administrators only!",ephemeral=True)
 rlp=rate_limit_protection=="yes"
 w=await i.channel.create_webhook(name="Disposable");T[w.id]=[limit,0,expected_message,rlp,deque()]
 v=discord.ui.View();v.add_item(discord.ui.Button(label=i.guild.name,url=f"https://discord.com/channels/{i.guild.id}/{i.channel.id}"))
 extra=" + Rate limit protection enabled." if rlp else ""
 try:
  await i.user.send(f"Your new Webhook URL is here with a message limit of {limit}{extra}. Do not share this around unless you want to.\n||{w.url}||\n-# This message was sent from:",view=v)
  await i.response.send_message("Check your DMs!",ephemeral=True)
 except:await i.response.send_message("Couldn't DM you. Enable DMs!",ephemeral=True)
@b.event
async def on_message(m):
 if not m.webhook_id or m.webhook_id not in T:return
 l,c,tmpl,rlp,times=T[m.webhook_id];now=time.time()
 if rlp:
  while times and now-times[0]>10:times.popleft()
  if len(times)>=5 or (times and now-times[-1]<1.5):
   try:await m.delete()
   except:pass
   return
  times.append(now)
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
