"""English manual pages for Culdcept DS (entries 831-886) - typeset onto clean backgrounds.

usage: python3 manual_pages.py ROMWORK OUTDIR [PREVIEW.png]
  ROMWORK has dat_jp/ and dat_eng/ (raw decompressed entries) and ../manual/bg_*.png
"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import manualtype as T, manualimg as M
from PIL import Image,ImageDraw
import numpy as np

BOXLINE=(74,66,49);BOXFILL=(255,247,231);ORANGE=(247,148,0);RED=(222,0,0)
W=T.WHITE;K=T.BLACK;BL=T.BLUE

class Page:
    def __init__(s,top,work):
        s.top=top;s.work=work
        s.bg=Image.open(os.path.join(work,'..','manual','bg_top.png' if top else 'bg_bot.png')).convert('RGB')
        s.c=T.Canvas(s.bg);s.im=s.c.im;s.d=s.c.d
    # primitives
    def text(s,x,y,t,size=None,bold=False,color=K,center=False,right=False,shadow=None):
        f=T.font(bold,size)
        if center: x-=f.getlength(t)/2
        if right: x-=f.getlength(t)
        if shadow: s.d.text((x+1,y+1),t,font=f,fill=shadow)
        s.d.text((x,y),t,font=f,fill=color)
    def para(s,t,x=None,y=None,width=None,size=None,lh=None,indent=None):
        if y is not None: s.c.y=y
        s.c.para(t,x=x,width=width,size=size,lh=lh,indent=indent)
    def gap(s,n): s.c.y+=n
    def head(s,t,size=None): s.c.para('**'+t+'**',size=size);s.c.y+=2
    def bullet(s,t,size=None,lh=None,x=None):
        x=T.LEFT if x is None else x
        s.d.rectangle((x,s.c.y+3,x+7,s.c.y+10),fill=K);s.c.para(t,x=x+11,size=size,lh=lh)
    def dot(s,t,size=None):
        s.d.rectangle((T.LEFT+3,s.c.y+6,T.LEFT+4,s.c.y+7),fill=K);s.c.para(t,x=T.LEFT+9,size=size)
    def note(s,t,size=None,lh=None):
        s.text(T.LEFT,s.c.y,'※',size=size);s.c.para(t,x=T.LEFT+15,size=size,lh=lh)
    def title(s,t,right=None):
        s.text(6,7,t,size=13,color=W)
        if right: s.text(right[0],7,right[1],size=13,color=W)
    def sub(s,t,r=None):
        s.d.rectangle((0,36,201,51),fill=ORANGE)
        s.text(7,37,t,size=12,color=K)
        if r: s.text(196,37,r,size=12,color=K,right=True)
    def box(s,x0,y0,x1,y1,top=True,bottom=True):
        s.d.rectangle((x0,y0,x1,y1),fill=BOXFILL)
        s.d.line((x0,y0,x0,y1),fill=BOXLINE);s.d.line((x1,y0,x1,y1),fill=BOXLINE)
        if top: s.d.line((x0,y0,x1,y0),fill=BOXLINE)
        if bottom: s.d.line((x0,y1,x1,y1),fill=BOXLINE)
    def paste(s,src,box,at): s.im.paste(src.crop(box),at)
    def icon(s,src,box,name,desc,size=11,lh=11,tx=31):
        y=s.c.y;s.paste(src,box,(10,y+1))
        s.c.para('**'+name+'**  '+desc,x=tx,indent=tx+8,size=size,lh=lh)
        s.c.y=max(s.c.y,y+box[3]-box[1]+2)+4
    def bar(s,kind,work):
        e=M.bottom_render(open(os.path.join(work,'dat_eng','0814.bin'),'rb').read()).convert('RGB')
        s.im.paste(e.crop((0,156,256,192)),(0,156))
        if kind=='gloss':
            j=M.bottom_render(open(os.path.join(work,'dat_jp','0854.bin'),'rb').read()).convert('RGB')
            s.im.paste(j.crop((158,158,198,192)),(158,158))

def jp(work,n):
    d=open(os.path.join(work,'dat_jp','%04d.bin'%n),'rb').read()
    return (M.top_render(d) if len(d)==25872 else M.bottom_render(d)).convert('RGB')

def flatfill(im,box,ref_cols):
    """fill box row by row with the median colour of reference columns (text-free) in that row"""
    a=np.asarray(im).copy();x0,y0,x1,y1=box
    for y in range(y0,y1):
        a[y,x0:x1]=np.median(a[y,ref_cols[0]:ref_cols[1]],axis=0).astype(np.uint8)
    im.paste(Image.fromarray(a))

# ---------------------------------------------------------------- pages
def curse(work,n,title,sub,subr,rows_top,rows_bot,note=None):
    out={}
    p=Page(True,work);J=jp(work,n);p.title(title);p.sub(sub,subr);p.c.y=57
    for (bx,name,desc) in rows_top: p.icon(J,bx,name,desc)
    out[n]=p.im
    q=Page(False,work);J2=jp(work,n+1);q.c.y=10
    for (bx,name,desc) in rows_bot: q.icon(J2,bx,name,desc)
    if note:
        for t in note: q.note(t,size=11,lh=12);q.gap(8)
    q.bar('full',work);out[n+1]=q.im
    return out

def ib(y): return (9,y-1,27,y+16)

def pages_curses(work):
    out={}
    # Curse Effects 1
    p=Page(True,work);p.title('Curse Effects  1');p.c.y=36
    p.head('What are Curse Effects?');p.gap(2)
    for t in ['Effects that keep influencing a Cepter or territory, caused by spells or creature abilities, are called {{Curse Effects}}.',
              'You can check a curse\'s name in {{Land Info}} and {{Cepter Info}}.',
              'Spells that apply curses can be identified by the {{spell card type icon}}.',
              'A target can only have one curse at a time.']:
        p.bullet(t,size=11,lh=12);p.gap(3)
    out[831]=p.im
    q=Page(False,work);J=jp(work,832);q.c.y=10
    q.bullet('Curse effects can be removed by:',size=12);q.gap(1)
    for t in ['The effect\'s duration running out','Moving or swapping the creature','Placing a different curse on it','Using a spell that removes curses']:
        q.dot(t,size=12)
    q.gap(10);q.bullet('A cursed target displays one of these icons above it:',size=12)
    q.paste(J,(13,112,49,130),(22,q.c.y+2))
    q.bar('full',work);out[832]=q.im
    out.update(curse(work,835,'Curse Effects  3','Creature / Land Curses','2/2',
        [(ib(64),'Spell Immunity','This territory cannot be targeted by spells'),
         (ib(92),'Toll Change','This territory\'s toll changes'),
         (ib(120),'Time Bomb','After a set time, Cepters within 1 square of it lose 50% of their Magic Power'),
         (ib(148),'Land Mine','The first Cepter to stop on this territory loses 40% of their Magic Power')],
        [],
        None))
    out.update(curse(work,837,'Curse Effects  4','Cepter Curses','1/2',
        [(ib(64),'No Summons','Cannot use creature cards'),
         (ib(92),'No Items','Cannot use items in battle'),
         (ib(120),'Spell Immunity','This Cepter cannot be targeted by spells'),
         (ib(148),'Lap Bonus Change','Changes the amount of the Lap Bonus')],
        [(ib(14),'No Assist','This Cepter\'s territories get no Assist Bonus or Boost effects'),
         (ib(42),'Cost Change','Changes the Magic Power needed to use cards'),
         (ib(70),'No Facilities','Cannot use Temples or Shops'),
         (ib(98),'Dice Control','Controls the die roll or the direction of movement')]))
    out.update(curse(work,839,'Curse Effects  5','Cepter Curses','2/2',
        [(ib(64),'Immobile','This Cepter\'s turns are skipped'),
         (ib(92),'Puppet','This Cepter is controlled by the computer'),
         (ib(120),'Toll Change','Changes the tolls of this Cepter\'s territories'),
         (ib(148),'Revelation','Can use Territory Command on any territory')],
        [(ib(14),'Soul Steal','Gains 50G of Magic Power for each creature destroyed'),
         (ib(42),'Life Force','Creatures and items cost 0G, but any spell used is nullified and this effect ends'),
         (ib(84),'Magic Leak','Loses a set amount of Magic Power every turn')]))
    # curse 836 had no icon rows: re-flow notes at top of the page
    q=Page(False,work);q.c.y=12
    for t in ['Curses that target a "territory" and curses that target a "creature" are both treated as curses on the territory, so only the one applied last remains.',
              'For curses that come from spells, the spell\'s name is shown next to the icon during the game.']:
        q.note(t,size=12,lh=13);q.gap(10)
    q.bar('full',work);out[836]=q.im
    return out

def pages_symbols(work):
    out={}
    p=Page(True,work);p.title('Symbols  1');p.c.y=38
    p.head('What are Symbols?');p.gap(3)
    p.para('Symbols are the emblems of the gods of the four attributes. At a {{Temple}}, you can buy or sell them for Magic Power equal to their value.',size=12,lh=13)
    p.gap(3);p.para('The "Symbol value" is added to your {{Total Magic Power}}.',size=12,lh=13)
    p.gap(7);p.note('Be careful: if you spend too much Magic Power on Symbols, you may not be able to use cards when you need them.',size=11,lh=12)
    out[841]=p.im
    # 842: symbol screen diagram
    q=Page(False,work);J=jp(work,842);im=J.copy()
    # clean the JP labels outside the diagram
    for bx in [(0,8,112,30),(184,8,256,56),(14,131,72,152),(84,131,114,152),(122,131,190,152),(208,131,256,152)]:
        im.paste(q.bg.crop(bx),bx[:2])
    q.im.paste(im);q.d=ImageDraw.Draw(q.im);q.c.im=q.im;q.c.d=q.d;d=q.d
    # area label box: erase JP text, keep gradient
    flatfill(q.im,(64,34,121,47),(122,132));flatfill(q.im,(134,34,179,47),(122,132))
    q.text(68,33,'Area 3/3',size=12,color=W);q.text(176,33,'West',size=12,color=W,right=True)
    # cepter names on the table rows
    flatfill(q.im,(6,97,62,110),(62,80));flatfill(q.im,(6,114,62,127),(62,80))
    q.text(8,96,'Merlin',size=12,color=W);q.text(8,113,'Miranda',size=12,color=W)
    q.text(8,13,'Symbol Screen',bold=True,size=12)
    q.text(186,9,'Area',bold=True,size=12);q.text(186,23,'(+Control',size=10);q.text(186,35,'Pad Up/',size=10);q.text(186,46,'Down)',size=10)
    q.text(14,136,'Cepter',bold=True,size=11);q.text(87,136,'Attr.',bold=True,size=11)
    q.text(122,136,'Value',bold=True,size=11);q.text(210,136,'Owned',bold=True,size=11)
    q.bar('full',work);out[842]=q.im
    # Symbols 2
    p=Page(True,work);p.title('Symbols  2');p.c.y=38
    p.head('Symbol Value');p.gap(3)
    p.para('When the value of the land in an {{Area}} changes, the value of that attribute\'s Symbols changes along with it.',size=12,lh=13)
    p.gap(8);p.note('In other words, buying Symbols of an attribute whose land is likely to be leveled up lets you raise your Total Magic Power later on.',size=11,lh=12)
    out[843]=p.im
    q=Page(False,work);J=jp(work,844);fire=(89,28,100,41)
    q.box(6,11,248,73)
    q.text(11,14,'(Ex)',size=11)
    q.paste(J,fire,(20,29));q.text(33,29,'Fire land in the West Area levels up',size=11)
    q.text(127,43,'↓',size=11,bold=True)
    q.paste(J,fire,(20,57));q.text(33,57,'Fire Symbols in the West Area go up',size=11)
    q.c.y=96;q.note('Symbols can also be sold at a Temple. Selling them once their value has risen is a good deal.',size=12,lh=13)
    q.bar('full',work);out[844]=q.im
    # Symbols 3
    p=Page(True,work);p.title('Symbols  3');p.c.y=38
    p.head('Symbols and the Lap Bonus');p.gap(3)
    p.para('If you own Symbols, at the {{Lap Bonus}} you receive a "Symbol Bonus" of 10% of the total value of your Symbols.',size=12,lh=13)
    p.gap(6);p.para('However, if several Cepters own the same kind of Symbol, only {{the one who owns the most of it}} gets the bonus. (If tied, neither gets it.)',size=12,lh=13)
    out[845]=p.im
    q=Page(False,work);J=jp(work,846)
    q.box(6,11,248,73)
    q.text(11,14,'(Ex)',size=11);q.paste(J,(90,14,102,27),(96,14))
    for y,a,b,c in [(14,'','',''),(28,'','G20','(Symbol value)'),(42,'Grubel','10','(Held by Grubel)'),(56,'Horowitz','30','(Held by Horowitz)')]:
        if a: q.text(20,y,a,size=11)
        if b: q.text(102,y,b,size=11,center=True)
        if c: q.text(128,y,c,size=11)
    q.text(128,14,'(Symbol attribute)',size=11)
    q.c.y=80;q.para('In this case, only Horowitz receives the Symbol Bonus.',size=12,lh=13)
    q.text(9,118,'Symbol Bonus:',bold=True,size=12)
    q.text(128,134,'20G \u00d7 30 \u00d7 10% = 60G',bold=True,size=12,center=True)
    q.bar('full',work);out[846]=q.im
    return out

def pages_book(work):
    out={}
    p=Page(True,work);p.title('Book  1');p.c.y=38
    p.head('What is a Book?');p.gap(3)
    p.para('A Book is a set of 50 cards used by a Cepter.',size=12,lh=13)
    p.gap(6);p.para('As you progress through the game, you will obtain many kinds of cards. You can choose the cards you want from your collection and put together a new Book. This is called {{Edit Book}}.',size=12,lh=13)
    out[847]=p.im
    q=Page(False,work);q.c.y=10
    q.head('Book Editing Rules',size=12);q.gap(2)
    for t in ['A Book is made up of 50 cards.','You can put up to 4 copies of the same card in a Book.',
              'Putting a card you own into a Book does not use it up. You can use a card in several Books at once, up to the number in your Stock.']:
        q.bullet(t,size=12,lh=13);q.gap(3)
    q.bar('full',work);out[848]=q.im
    p=Page(True,work);p.title('Book  2');p.c.y=38
    p.head('About Books');p.gap(3)
    for t in ['Right after you create a new Cepter, you own exactly 50 cards, so you cannot edit your Book.',
              'Once all 50 cards have been drawn, the Book is shuffled and all 50 cards return.',
              'Cards destroyed or stolen during a game also return once the game is over.']:
        p.bullet(t,size=12,lh=13);p.gap(3)
    out[849]=p.im
    q=Page(False,work);J=jp(work,850);im=J.copy()
    im.paste(q.bg.crop((0,8,110,124)),(0,8));im.paste(q.bg.crop((110,8,115,80)),(110,8));im.paste(q.bg.crop((0,126,94,152)),(0,126))
    q.im.paste(im);q.d=ImageDraw.Draw(q.im);q.c.im=q.im;q.c.d=q.d
    flatfill(q.im,(120,19,238,34),(239,243))
    q.text(122,20,'Types / Cards',size=11,color=W);q.text(236,20,'27/50',size=11,color=W,right=True)
    q.text(8,13,'Book Info Panel',bold=True,size=11)
    q.c.y=30;q.para('Shows the types and number of cards in the Book.',x=12,width=96,size=11,lh=12)
    q.text(108,103,'Card Types / Count',bold=True,size=10,right=True)
    q.text(8,131,'Type Ratios',bold=True,size=11)
    q.bar('full',work);out[850]=q.im
    # Book 3 (box spans both screens)
    p=Page(True,work);p.title('Book  3');p.c.y=37
    p.head('Book Editing Tips');p.gap(1)
    p.para('There is no single right way, but here is one way to make your starting Book stronger.',size=11,lh=12)
    p.box(6,92,250,195,bottom=False);p.c.y=96
    for t in ['Key creatures for your strategy should make up about half of the Book.',
              'Add extra copies of cards you want early, so you draw them more often.',
              'Mind the {{Usage Requirements}} of creatures and spells. Go easy on strict ones.']:
        p.bullet(t,size=11,lh=12,x=10);p.gap(3)
    out[851]=p.im
    q=Page(False,work);q.box(6,-5,248,110,top=False);q.c.y=4
    for t in ['Pick strong items even if they cost more, but mind the {{Item Limit}} of your creatures.',
              'Sticking to about 2 {{Attributes}} makes {{Chains}} easier to build.',
              'Swapping cards while keeping your starting Book\'s proportions helps keep it balanced.']:
        q.bullet(t,size=11,lh=12,x=10);q.gap(3)
    q.c.y=118;q.note('As you play more, you will gradually develop your own Book style.',size=12,lh=13)
    q.bar('full',work);out[852]=q.im
    return out

GLOSSARY=[
('G (Gain)','The unit of Magic Power, "Gain". It is spent to use cards and so on.'),
('HP','A creature\'s durability. It goes down when the creature takes damage, and the creature is destroyed when it reaches 0.'),
('MHP','Max HP (maximum HP).'),
('ST','A creature\'s attack power. In battle, this value is dealt to the opponent as damage.'),
('V Book (Virtual Book)','A kind of external data that lets you use a Book another Cepter has used. Cards not in your Stock can be used too, but you do not actually obtain them.'),
('Item','Cards that help in battle. Divided into weapons, armor, tools and scrolls.'),
('Item Limit','A marking on the card info panel. A creature with this marking cannot use the items shown.'),
('Steal Item','Creature ability. At the start of battle, steals the opponent\'s item and uses it.'),
('Destroy Item','Creature ability. At the start of battle, destroys the opponent\'s item so it cannot be used.'),
('Empty Land','Land that is not anyone\'s territory.'),
('Area','A section of the map. Every land belongs to one of the Areas.'),
('Support','Creature ability. Lets you use creature cards in your hand as items.'),
('Support Creature','A creature card used as an item through the Support ability.'),
('Boost','Creature ability. While deployed, changes the ST or HP of creatures that meet its conditions in battles it is not part of.'),
('Penetration','Creature ability. Deals damage while ignoring the Land Bonus.'),
('Round Limit','An end condition. The game ends when the set number of rounds is over.'),
('Base ST / Base HP','A creature\'s own ST or HP, without items or abilities (the values in the card description). Some effects only work on these values.'),
('Critical Hit','Creature ability. Under certain conditions, damage to the opponent is multiplied by 1.5.'),
('Creature','The living things of Ryuaid. Most are influenced by one of the four gods of fire, water, earth and air.'),
('Move Creature','A command that moves a creature on your territory to an adjacent land.'),
('Swap Creature','A command that swaps a creature on your territory with one in your hand.'),
('Game Rules','The rules of a game, set when the match starts.'),
('Attack','The normal attack on the battle screen. Deals damage equal to ST to the opponent.'),
('Successful Attack','Dealing 1 or more damage to the opponent with an attack in battle. Some abilities trigger at this point. A scroll does not count as the creature\'s own attack, so these abilities do not trigger with scrolls.'),
('Attacks Last','Creature ability. The opponent strikes first, even when this creature is invading.'),
('Symbol','Emblems of the attribute gods, obtained at Temples. Their value changes with the strength of that god (the total land value in that Area).'),
('Symbol Value','The value of each kind of Symbol you own multiplied by how many you own. Symbol Magic Power.'),
('Confusion','Curse effect. On a successful attack, the creature also takes 30% of the damage it dealt.'),
('Regeneration','Creature ability. HP fully recovers at the end of battle.'),
('Sudden Death','A mode where the game ends when a Cepter runs out of Magic Power after someone has reached half the Goal MP.'),
('Assist Bonus','If adjacent lands are your territories, your creature\'s ST in battle is increased. ST+10 per territory.'),
('Lap Recovery','At the Lap Bonus, your creatures recover 20% of their MHP.'),
('Laps','The number of times you have passed every Fort and returned to the Castle since the game started, plus 1. (Your first trip back to the Castle is lap 1.)'),
('Lap Bonus','Magic Power you get when you pass every Fort and return to the Castle. Base amount + Territory Bonus + Symbol Bonus.'),
('Summon','When a Cepter brings a creature out of a card into the world.'),
('User','The Cepter who controls that creature or spell.'),
('Info Command','A command for getting various information. Can also be opened with the R Button.'),
('Castle','Special terrain. The start and goal point. Return here after reaching the Goal MP to win. Stopping here lets you use Territory Command on all your territories.'),
('Invasion','Sending a creature into an enemy territory. The invader gets the Assist Bonus, but not the Land Bonus.'),
('Stock','All the cards a Cepter owns.'),
('Spell','A magic incantation whose effect comes from a spell card. Spell cards are used before you roll the die and move.'),
('Temple','Special terrain where the power of the four attribute gods gathers. You can buy Symbols here, or exchange them for Magic Power.'),
('Cepter','People with the special power to draw strength from cards (the players).'),
('Full Recovery','Fully restoring HP to MHP.'),
('Attacks First','Creature ability. Strikes first, even when defending.'),
('Battle Start','The time from the start of a battle until the first creature attacks. Some abilities trigger during this time.'),
('Battle End','The time from when both creatures have attacked until the battle result is shown. Some abilities trigger during this time, but the creature that has them must survive.'),
('Total Magic Power','Land value + Symbol value + Magic Power. Shown on the bottom row of the status panel.'),
('Instant Death','Creature ability. On a successful attack, destroys the opponent no matter how much HP it has left.'),
('Attribute','Shows which of the four gods a land or creature is influenced by: fire, water, earth or air.'),
('Turn','One set of actions by a single Cepter.'),
('Can\'t Be Targeted','Cannot be chosen as the target of spells or abilities. Still affected by effects that do not target (such as spells that affect everything).'),
('Die','A pendant set with a crystal, which decides how far a Cepter moves.'),
('Opponent','In card descriptions, the enemy creature in battle. Sometimes called the "enemy".'),
('Damage','Loss of HP from a creature\'s attack, a spell, and so on.'),
('Terrain','The type of a land. Divided into normal terrain, where creatures can be deployed, and special terrain, where they cannot but which has special effects.'),
('Land Bonus','When a creature is deployed on land of its own attribute, its HP in battle is increased. HP+10 per land level.'),
('Alter Land','A command that changes the attribute of your territory to a different one.'),
('Map Command','A command for viewing the whole map.'),
('Toll','Magic Power taken from an enemy Cepter who stops on your territory. It rises with the land level and the number of lands in the chain.'),
('Warp Gate','Special terrain. A Cepter who stops here is sent to another location.'),
('Tool','A kind of item with various effects in battle.'),
('Alliance','A game mode where two or more Cepters work together.'),
('Poison','Curse effect. A creature with it loses HP at the end of battle.'),
('Land','A square on the game map.'),
('Land Value','The Magic Power hidden in a land. Land Magic Power. It is added to Total Magic Power.'),
('Land Level','When a land\'s level goes up, its value rises and its Land Bonus increases.'),
('Fort','Special terrain. A checkpoint. Pass every Fort and return to the Castle to get the Lap Bonus.'),
('Fort Bonus','Magic Power you get when you pass a Fort you have not passed yet.'),
('Sleep','Curse effect. No toll can be collected on a territory with it.'),
('Remaining Book','The cards in the Book that have not been drawn into your hand, or their number.'),
('Curse Effect','An effect that keeps influencing a territory (land) or a Cepter. Shown by a speech-bubble icon.'),
('Deploy','Placing a creature on a land to make it your territory.'),
('Destroyed (Creature)','A summoned creature being removed from the game because its HP reached 0 or by another effect. Cards destroyed as cards before being summoned (by hand-destroying spells, or abilities that destroy items in battle) do not count.'),
('Weapon','A kind of item. Mainly raises ST in battle.'),
('Book','A set of 50 cards that Cepters use against each other. Named for being bound together like a book.'),
('Transform','Creature ability. Turns into another creature. Can be temporary or permanent.'),
('Defense','A creature already deployed protecting its territory. It gets both the Assist Bonus and the Land Bonus.'),
('Defensive','Creature ability. Cannot be used to invade, and cannot be moved with Territory Command.'),
('Armor','A kind of item. Mainly raises HP in battle.'),
('Shrine','Special terrain. You can hear the oracle of the gods here, and something unpredictable happens.'),
('Scroll','A kind of item. Deals damage ignoring the Land Bonus, or has special effects.'),
('Scroll Critical Hit','Creature ability. Scroll Attack damage is multiplied by 1.5. Does not stack with scrolls that have Critical Hit.'),
('Scroll Attack','Attacking with a scroll used as an item. The creature does not attack itself; it deals damage using the scroll\'s ST, or causes special effects.'),
('Paralysis','Curse effect. A creature with it cannot attack or use items or abilities.'),
('Magic Power','G (Gain). Spent on using cards, paying tolls, leveling up land and so on. Shown on the top row of the status panel.'),
('Neutralize','Creature ability. Takes no damage in battle from opponents that meet certain conditions.'),
('Round','From one Cepter\'s turn until that Cepter\'s next turn.'),
('Territory','Land with a creature deployed on it.'),
('Territory Command','A command usable on your own territory that you passed this turn, such as Land Level Up or Alter Land.'),
('Ryuaid','The world where this game takes place. It was created by the god Culdra.'),
('Rarity','How rare a card is. There are four kinds: N (Normal), S (Strange), R (Rare) and E (Extra). N appears most often and R least. E only appears when special conditions are met.'),
('Chain (Land Chain)','Owning several lands of the same attribute in the same Area. Raises land value and tolls.'),
]

GT=(36,189);GB=(5,155)
def gloss_measure(term,text,ts,ds,lh):
    return 12+len(T.layout(text,T.LEFT+8,T.RIGHT-T.LEFT-8,size=ds))*lh+3

def pages_glossary(work,ts=12,ds=11,lh=11,npairs=17):
    import re
    ents=sorted(GLOSSARY,key=lambda e:re.sub(r'[^a-z0-9]','',e[0].lower()))
    def flow(slack):
        halves=[];cur=[];y=GT[0];limits=[GT,GB];h=0
        for e in ents:
            need=gloss_measure(*e,ts,ds,lh)
            if y+need>limits[h%2][1]-slack and cur:
                halves.append(cur);cur=[];h+=1;y=limits[h%2][0]
            cur.append(e);y+=need
        halves.append(cur);return halves
    slack=0
    while len(flow(slack+1))<=2*npairs-1: slack+=1
    halves=flow(slack)
    assert len(halves)<=2*npairs-1,('glossary overflow',len(halves))
    while len(halves)<2*npairs: halves.append([])
    out={}
    for i in range(npairs):
        top,bot=halves[2*i],halves[2*i+1]
        ini=[e[0][:2] for e in top+bot if e]
        rng=(ini[0]+' – '+ini[-1]) if ini else ''
        p=Page(True,work);p.title('Glossary %d/%d'%(i+1,npairs),(128,rng) if rng else None)
        for pg,lst,(y0,_) in ((p,top,GT),):
            pg.c.y=y0
            for t,d in lst: pg.c.para('**'+t+'**',size=ts,lh=12);pg.c.para(d,x=T.LEFT+8,size=ds,lh=lh);pg.c.y+=3
        out[853+2*i]=p.im
        q=Page(False,work);q.c.y=GB[0]
        for t,d in bot: q.c.para('**'+t+'**',size=ts,lh=12);q.c.para(d,x=T.LEFT+8,size=ds,lh=lh);q.c.y+=3
        if i==npairs-1:   # keep the old man illustration
            J=jp(work,886);a=np.asarray(J).astype(int);b=np.asarray(q.bg).astype(int)
            m=(np.abs(a-b).sum(2)>60);m[:,:140]=False;m[156:]=False
            q.im.paste(J,(0,0),Image.fromarray((m*255).astype(np.uint8)))
        q.bar('gloss',work);out[854+2*i]=q.im
    return out,len([h for h in halves if h])

def all_pages(work):
    out={}
    out.update(pages_curses(work));out.update(pages_symbols(work));out.update(pages_book(work))
    g,n=pages_glossary(work);out.update(g);print('glossary halves used',n)
    return out

if __name__=='__main__':
    work,outdir=sys.argv[1],sys.argv[2];os.makedirs(outdir,exist_ok=True)
    pages=all_pages(work)
    for n,im in sorted(pages.items()):
        orig=open(os.path.join(work,'dat_jp','%04d.bin'%n),'rb').read()
        enc=T.encode_top(im,orig) if len(orig)==25872 else T.encode_bottom(im,orig)
        open(os.path.join(outdir,'%04d.bin'%n),'wb').write(enc)
    if len(sys.argv)>3:
        prev=sys.argv[3];os.makedirs(prev,exist_ok=True)
        for n in range(831,887,2):
            if n in (833,): continue
            t=M.top_render(open(os.path.join(outdir,'%04d.bin'%n),'rb').read()).convert('RGB')
            b=M.bottom_render(open(os.path.join(outdir,'%04d.bin'%(n+1)),'rb').read()).convert('RGB')
            s=Image.new('RGB',(256,384));s.paste(t,(0,0));s.paste(b,(0,192));s.save(os.path.join(prev,'p%d.png'%n))
