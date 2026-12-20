#!/usr/bin/env python3
"""Generates the episode-1 shot list (markdown + json) for the AI drama."""
import json
import math
import sys
from pathlib import Path

OUT = Path(sys.argv[1])

VOICES = {
    "VIVIAN": ("Bernadette", "2otYROpSb1JJz46llGht"),
    "NOAH": ("Matt", "PWJZIB053RxeJa0GQo0W"),
    "JULIAN": ("Antonio", "9q9deeS9jAvkExj8rb2Q"),
    "NARRATOR": ("Jason", "FmtiHEcHpocK7YiZwa46"),
    "OFFICIANT": ("Amir", "YPRmL2oHPibcUwJtQnPM"),
    "DRIVER": ("Glen", "TYUYa0yb237TBkUqLxZR"),
}

CHAR = {
    "VIVIAN": "Vivian Hale, a 30-year-old woman with sleek dark-brown hair in a low bun, sharp hazel eyes, "
              "pearl earrings, an elegant long-sleeved ivory silk wedding gown",
    "VIVIAN_COAT": "Vivian Hale, a 30-year-old woman with sleek dark-brown hair in a low bun, sharp hazel eyes, "
                   "pearl earrings, a camel wool coat over an ivory silk wedding gown",
    "NOAH": "Noah, a 31-year-old man with short tousled dark-blond hair, light stubble, calm grey-blue eyes, "
            "a navy work jacket over a plain white t-shirt",
    "NOAH_TOOLS": "Noah, a 31-year-old man with short tousled dark-blond hair, light stubble, calm grey-blue eyes, "
                  "a navy work jacket over a plain white t-shirt, a worn leather tool belt",
    "JULIAN": "Julian Price, a 33-year-old man with slicked-back black hair, a square jaw, a tailored black tuxedo "
              "with a silver tie and a gold watch",
    "OFFICIANT": "the officiant, a 60-year-old Black man with a short grey beard and round glasses, in a dark suit",
    "DRIVER": "Thomas, a 55-year-old chauffeur with neat grey hair, a black suit and a black cap",
    "HOST": "the host, a 35-year-old man with short brown hair, a warm smile and a grey knit sweater",
}

LOC = {
    "BALLROOM": "a grand art-deco hotel ballroom, white flower arches, gold chandeliers, rows of chairs with "
                "well-dressed guests, warm golden evening light",
    "BALLROOM_LATE": "the same grand art-deco hotel ballroom late at night, half the chairs empty and scattered, "
                     "wilting white flowers, gold chandeliers dimmed",
    "LOBBY": "a marble hotel lobby with a huge antique brass wall clock stopped at two minutes to twelve, "
             "chandeliers, potted palms, evening light",
    "LIBRARY": "a quiet wood-panelled hotel library bar with green leather armchairs, a crackling fireplace "
               "and amber lamp light",
    "LOBBY_MIDNIGHT": "the same marble hotel lobby, empty at midnight, a huge antique brass wall clock, chandeliers dimmed",
    "SUITE": "a dark luxury hotel suite with floor-to-ceiling windows over a city skyline at night",
    "STREET": "the hotel entrance at night, light rain, wet pavement reflecting golden lights, a revolving door "
              "and a dark green canopy",
    "BAR": "a dim hotel cocktail bar with backlit bottles and blue night light",
    "STUDIO": "a cozy podcast studio with a desk microphone, warm bokeh lights and bookshelves behind",
}

STYLE = ("Photorealistic cinematic drama, 16:9, 24 fps, shallow depth of field, soft film grain, "
         "consistent characters from reference images.")
NEG = "No subtitles, no on-screen text, no logos, no music."

# Each shot: (scene, speaker or None, line_en, line_ru, emotion tag, location, [characters], action, camera, fixed duration or None)
S = []


def shot(scene, speaker, en, ru, tag, loc, chars, action, camera, dur=None):
    S.append(dict(scene=scene, speaker=speaker, en=en, ru=ru, tag=tag, loc=loc,
                  chars=chars, action=action, camera=camera, dur=dur))


# --- Scene 1. Cold open -------------------------------------------------------
sc = 1
shot(sc, "NARRATOR", "On the night of her thirtieth birthday, Vivian Hale had four hours to find a husband.",
     "В ночь своего тридцатилетия у Вивиан Хейл было четыре часа, чтобы найти мужа.", "warm, intriguing",
     "LOBBY", [], "The hands of the huge antique brass clock, frozen at two minutes to twelve, dust in the light",
     "slow push-in on the clock face")
shot(sc, "NARRATOR", "Or lose the company her father built with his own hands.",
     "Или потерять компанию, которую её отец построил своими руками.", "serious",
     "SUITE", ["VIVIAN"], "Vivian stands alone at the window in her wedding gown, her reflection over the city lights",
     "slow dolly from behind her shoulder")
shot(sc, "NARRATOR", "The man she chose was fixing a broken clock.",
     "Мужчина, которого она выбрала, чинил сломанные часы.", "light, curious",
     "LOBBY", ["NOAH_TOOLS"], "Noah stands on a tall wooden ladder, opening the glass face of the giant clock, a work lamp lights his face",
     "low angle, slight upward tilt")
shot(sc, "NARRATOR", "She thought she was buying a year of his time. She had no idea who he really was.",
     "Она думала, что покупает год его времени. Она понятия не имела, кто он на самом деле.", "slow, mysterious",
     "LOBBY", ["NOAH_TOOLS"], "Noah glances down over his shoulder with a faint knowing smile",
     "close-up, rack focus from the clock gears to his eyes")
shot(sc, None, "", "", "", "LOBBY", [],
     "Title card moment: the clock's pendulum hangs still, the lobby chandeliers dim to black (title 'Episode 1. The Midnight Contract' is added in editing)",
     "static wide, fade to black", dur=4)

# --- Scene 2. Ballroom, 8:00 PM -----------------------------------------------
sc = 2
shot(sc, None, "", "", "", "BALLROOM", [],
     "Establishing shot: guests in their seats, a string quartet playing, an empty altar under a flower arch",
     "slow crane down over the guests", dur=5)
shot(sc, "OFFICIANT", "Ms. Hale, the groom is twenty minutes late. Should we wait a little longer?",
     "Мисс Хейл, жених опаздывает на двадцать минут. Подождём ещё немного?", "polite, concerned",
     "BALLROOM", ["OFFICIANT", "VIVIAN"], "The officiant leans toward Vivian at the altar and speaks quietly",
     "medium two-shot")
shot(sc, "VIVIAN", "He'll be here. Julian has never missed a deadline in his life.",
     "Он придёт. Джулиан ни разу в жизни не сорвал дедлайн.", "calm, controlled",
     "BALLROOM", ["VIVIAN"], "Vivian answers with a composed face while her fingers tighten on the white bouquet",
     "close-up, then tilt down to her hands")
shot(sc, None, "", "", "", "BALLROOM", ["JULIAN"],
     "The tall ballroom doors swing open; Julian strolls in without hurry, adjusting his cufflinks; guests turn their heads",
     "wide from the altar, slow push-in", dur=4)
shot(sc, "JULIAN", "Sorry I'm late, everyone. I had a meeting that couldn't wait.",
     "Простите за опоздание. У меня была встреча, которую нельзя было отложить.", "smug, relaxed",
     "BALLROOM", ["JULIAN"], "Julian walks down the aisle, smiling at the guests on both sides",
     "tracking shot backwards in front of him")
shot(sc, "VIVIAN", "A meeting. On our wedding day.",
     "Встреча. В день нашей свадьбы.", "cold",
     "BALLROOM", ["VIVIAN"], "Vivian watches him approach without moving",
     "medium close-up")
shot(sc, "JULIAN", "About our wedding day, Vivian. I've made a decision.",
     "Насчёт нашей свадьбы, Вивиан. Я принял решение.", "smooth, teasing",
     "BALLROOM", ["JULIAN", "VIVIAN"], "Julian stops in front of her at the altar, hands in pockets",
     "over-the-shoulder from Vivian toward Julian")
shot(sc, "JULIAN", "I'm not going to marry you.",
     "Я не собираюсь на тебе жениться.", "fake regret, smiling",
     "BALLROOM", ["JULIAN"], "Julian says it loudly enough for the front rows to hear",
     "close-up")
shot(sc, None, "", "", "", "BALLROOM", [],
     "The guests gasp and whisper, a woman covers her mouth, the quartet stops playing",
     "wide reaction shot, quick pan across the rows", dur=3)
shot(sc, "VIVIAN", "Say that again. Slowly. In front of everyone.",
     "Повтори. Медленно. При всех.", "quiet, controlled anger",
     "BALLROOM", ["VIVIAN"], "Vivian lifts her chin and does not blink",
     "slow push-in on her face")
shot(sc, "JULIAN", "I'm not marrying you. And I'm not sorry.",
     "Я на тебе не женюсь. И мне не жаль.", "confident",
     "BALLROOM", ["JULIAN"], "Julian leans slightly closer, still smiling",
     "close-up, low angle")
shot(sc, "VIVIAN", "Five years, Julian. You had five years to say no.",
     "Пять лет, Джулиан. У тебя было пять лет, чтобы сказать нет.", "hurt, holding it in",
     "BALLROOM", ["VIVIAN"], "A tear forms but does not fall; her voice stays level",
     "extreme close-up on her eyes")
shot(sc, "JULIAN", "And in five years you never once asked what I wanted.",
     "А за пять лет ты ни разу не спросила, чего хочу я.", "cutting",
     "BALLROOM", ["JULIAN"], "Julian straightens his silver tie",
     "medium close-up")
shot(sc, "VIVIAN", "Then tell me. What do you want?",
     "Тогда скажи. Чего ты хочешь?", "sharp",
     "BALLROOM", ["VIVIAN", "JULIAN"], "They face each other under the flower arch",
     "profile two-shot")
shot(sc, "JULIAN", "Your company.",
     "Твою компанию.", "slow, savoring it",
     "BALLROOM", ["JULIAN"], "Julian lets the words hang, then smiles wider",
     "tight close-up", dur=3)
shot(sc, "JULIAN", "I signed with Varrick Holdings this afternoon. I'm their newest partner.",
     "Сегодня днём я подписал контракт с Varrick Holdings. Я их новый партнёр.", "proud",
     "BALLROOM", ["JULIAN"], "Julian taps the gold watch on his wrist as if checking the time",
     "medium shot")
shot(sc, "VIVIAN", "Varrick has been trying to swallow Hale Logistics for three years.",
     "Varrick три года пытается проглотить Hale Logistics.", "realizing, colder",
     "BALLROOM", ["VIVIAN"], "Color drains from Vivian's face as she understands",
     "slow push-in")
shot(sc, "JULIAN", "And tonight they finally will. Read your grandfather's will again, darling.",
     "И сегодня наконец проглотят. Перечитай завещание деда, дорогая.", "mocking",
     "BALLROOM", ["JULIAN"], "Julian leans in to whisper near her ear",
     "over-the-shoulder close")
shot(sc, "JULIAN", "If you're not married by midnight, your voting shares go to the board.",
     "Если к полуночи ты не выйдешь замуж, твои голосующие акции отходят совету директоров.", "precise",
     "BALLROOM", ["JULIAN", "VIVIAN"], "Julian holds up his phone toward her face",
     "two-shot, shallow focus on Julian")
shot(sc, "JULIAN", "And as of today, the board belongs to us.",
     "А с сегодняшнего дня совет принадлежит нам.", "triumphant",
     "BALLROOM", ["JULIAN"], "Julian spreads his hands like a showman",
     "low angle medium shot")
shot(sc, "VIVIAN", "You planned this. The date, the venue. Everything.",
     "Ты всё спланировал. Дату, место. Всё.", "disbelief",
     "BALLROOM", ["VIVIAN"], "Vivian takes half a step back, gripping the bouquet",
     "medium close-up, handheld")
shot(sc, "JULIAN", "I picked your birthday. I thought that was a nice touch.",
     "Я выбрал твой день рождения. Мне показалось, это красивый штрих.", "laughing",
     "BALLROOM", ["JULIAN"], "Julian laughs softly",
     "close-up")
shot(sc, "OFFICIANT", "Sir, I think you should leave.",
     "Сэр, думаю, вам лучше уйти.", "firm",
     "BALLROOM", ["OFFICIANT", "JULIAN"], "The officiant steps between them",
     "medium two-shot")
shot(sc, "JULIAN", "Oh, I'm leaving. The bar here is excellent.",
     "О, я ухожу. Здесь отличный бар.", "dismissive",
     "BALLROOM", ["JULIAN"], "Julian turns away from the altar toward the guests",
     "medium shot, turning")
shot(sc, "JULIAN", "Enjoy the cake, everyone. Hale Logistics is paying for it. While it still can.",
     "Угощайтесь тортом. Платит Hale Logistics. Пока ещё может.", "showman, cruel",
     "BALLROOM", ["JULIAN"], "Julian raises a hand to the room and walks out down the aisle",
     "wide from behind the altar")
shot(sc, None, "", "", "", "BALLROOM", [],
     "Guests stand up, whispering; a few walk out; a waiter freezes with a tray of champagne",
     "wide, slow pan", dur=4)
shot(sc, "VIVIAN", "Four hours.",
     "Четыре часа.", "to herself, shaky breath",
     "BALLROOM", ["VIVIAN"], "Vivian looks at her slim wristwatch, alone at the altar",
     "close-up on her face, then the watch", dur=3)
shot(sc, "NARRATOR", "Most people would have cried. Vivian Hale did the math.",
     "Большинство бы расплакались. Вивиан Хейл начала считать.", "admiring",
     "BALLROOM", ["VIVIAN"], "Vivian drops the bouquet on a chair, straightens her back and walks out through a side door",
     "tracking shot behind her")

# --- Scene 3. Lobby, 8:40 PM --------------------------------------------------
sc = 3
shot(sc, None, "", "", "", "LOBBY", ["VIVIAN"],
     "Vivian crosses the marble lobby fast, the gown trailing behind her; staff look away",
     "wide, side tracking", dur=4)
shot(sc, None, "", "", "", "LOBBY", ["NOAH_TOOLS"],
     "Noah on the ladder works inside the open clock with a small screwdriver, gears shining",
     "medium shot from below", dur=3)
shot(sc, "NOAH", "Careful. The floor's wet under the clock. I spilled the oil.",
     "Осторожно. Под часами мокрый пол. Я пролил масло.", "friendly, calm",
     "LOBBY", ["NOAH_TOOLS"], "Noah calls down to her without stopping his work",
     "high angle from the ladder looking down")
shot(sc, "VIVIAN", "Then put up a sign.",
     "Тогда поставьте табличку.", "distracted, curt",
     "LOBBY", ["VIVIAN"], "Vivian stops mid-step and looks up",
     "low angle up at her face", dur=3)
shot(sc, "NOAH", "I did. You walked right past it.",
     "Поставил. Вы прошли прямо мимо неё.", "amused",
     "LOBBY", ["NOAH_TOOLS", "VIVIAN"], "Noah nods toward a small yellow wet-floor stand next to her shoes",
     "two-shot, tilt down to the stand")
shot(sc, "VIVIAN", "Of course I did. Tonight I walk past everything.",
     "Конечно прошла. Сегодня я прохожу мимо всего.", "tired exhale",
     "LOBBY", ["VIVIAN"], "Vivian lets out a breath, shoulders dropping for the first time",
     "medium close-up")
shot(sc, "NOAH", "Bad day?",
     "Плохой день?", "gentle",
     "LOBBY", ["NOAH_TOOLS"], "Noah rests his arm on the ladder",
     "close-up", dur=3)
shot(sc, "VIVIAN", "My fiancé just left me at the altar to steal my company.",
     "Мой жених только что бросил меня у алтаря, чтобы украсть мою компанию.", "flat, bitter",
     "LOBBY", ["VIVIAN"], "Vivian says it plainly, almost amused at how it sounds",
     "medium shot")
shot(sc, "NOAH", "That's not a bad day. That's a bad year, all in one evening.",
     "Это не плохой день. Это плохой год, уместившийся в один вечер.", "soft, warm",
     "LOBBY", ["NOAH_TOOLS"], "Noah climbs down two steps to be closer",
     "medium shot")
shot(sc, "VIVIAN", "Is that clock ever going to work?",
     "Эти часы вообще когда-нибудь пойдут?", "small laugh despite herself",
     "LOBBY", ["VIVIAN"], "A faint smile breaks through as she looks at the clock",
     "close-up")
shot(sc, "NOAH", "It stopped at two minutes to midnight thirty years ago. Nobody could fix it.",
     "Они остановились без двух минут полночь тридцать лет назад. Никто не смог их починить.", "storytelling",
     "LOBBY", ["NOAH_TOOLS"], "Noah taps the brass frame of the clock",
     "medium shot, clock face behind him")
shot(sc, "VIVIAN", "And you can?",
     "А вы сможете?", "skeptical",
     "LOBBY", ["VIVIAN"], "Vivian raises an eyebrow",
     "close-up", dur=3)
shot(sc, "NOAH", "Give me till midnight.",
     "Дайте мне время до полуночи.", "confident, light",
     "LOBBY", ["NOAH_TOOLS"], "Noah smiles and turns back to the gears",
     "close-up", dur=3)
shot(sc, None, "", "", "", "LOBBY", ["VIVIAN"],
     "Vivian looks up at him; her eyes narrow as an idea forms",
     "slow push-in to extreme close-up of her eyes", dur=3)
shot(sc, "VIVIAN", "Are you married?",
     "Вы женаты?", "sudden, businesslike",
     "LOBBY", ["VIVIAN"], "Vivian asks it like a job interview question",
     "medium close-up", dur=3)
shot(sc, "NOAH", "That's usually the third question. Not the first.",
     "Обычно это третий вопрос. А не первый.", "surprised, amused",
     "LOBBY", ["NOAH_TOOLS"], "Noah stops working and turns fully toward her",
     "close-up")
shot(sc, "VIVIAN", "Answer it.",
     "Отвечайте.", "commanding",
     "LOBBY", ["VIVIAN"], "Vivian folds her arms",
     "medium close-up", dur=3)
shot(sc, "NOAH", "No. Never been.",
     "Нет. Никогда не был.", "honest",
     "LOBBY", ["NOAH_TOOLS"], "Noah shrugs slightly",
     "close-up", dur=3)
shot(sc, "VIVIAN", "Girlfriend? Debts? Criminal record?",
     "Девушка? Долги? Судимость?", "rapid, checking a list",
     "LOBBY", ["VIVIAN"], "Vivian counts on her fingers",
     "medium close-up")
shot(sc, "NOAH", "No, no, and one parking ticket in college.",
     "Нет, нет и один штраф за парковку в колледже.", "playful",
     "LOBBY", ["NOAH_TOOLS"], "Noah grins",
     "close-up")
shot(sc, "VIVIAN", "What's your name?",
     "Как вас зовут?", "softer",
     "LOBBY", ["VIVIAN"], "Vivian steps closer to the ladder",
     "two-shot", dur=3)
shot(sc, "NOAH", "Noah.",
     "Ноа.", "simple",
     "LOBBY", ["NOAH_TOOLS"], "Noah wipes his hands on a rag",
     "close-up", dur=3)
shot(sc, "VIVIAN", "Noah. Come down from that ladder. I have a business proposal.",
     "Ноа. Спускайтесь с лестницы. У меня к вам деловое предложение.", "decisive",
     "LOBBY", ["VIVIAN", "NOAH_TOOLS"], "Vivian turns and walks toward the library doors, expecting him to follow",
     "wide, Noah in foreground")
shot(sc, None, "", "", "", "LOBBY", ["NOAH_TOOLS"],
     "Noah climbs down, unbuckles the tool belt, hangs it on the ladder and follows her with curious amusement",
     "medium tracking shot", dur=4)

# --- Scene 4. Library bar, 9:05 PM -------------------------------------------
sc = 4
shot(sc, None, "", "", "", "LIBRARY", ["VIVIAN", "NOAH"],
     "Vivian sits by the fireplace with a laptop and hotel stationery; Noah sits opposite with a glass of water",
     "wide establishing, slow dolly in", dur=4)
shot(sc, "VIVIAN", "One year. You marry me tonight, and we live as husband and wife. On paper.",
     "Один год. Вы женитесь на мне сегодня, и мы живём как муж и жена. На бумаге.", "businesslike",
     "LIBRARY", ["VIVIAN"], "Vivian speaks without looking up from the laptop",
     "medium close-up, firelight on her face")
shot(sc, "VIVIAN", "In return, you get two million dollars. Paid monthly.",
     "Взамен вы получаете два миллиона долларов. Ежемесячными выплатами.", "matter-of-fact",
     "LIBRARY", ["VIVIAN"], "Vivian turns the laptop toward him",
     "over-the-shoulder from Noah")
shot(sc, "NOAH", "You don't even know my last name.",
     "Вы даже не знаете мою фамилию.", "calm, curious",
     "LIBRARY", ["NOAH"], "Noah doesn't look at the screen; he looks at her",
     "close-up")
shot(sc, "VIVIAN", "I don't need your last name. I need your signature before midnight.",
     "Мне не нужна ваша фамилия. Мне нужна ваша подпись до полуночи.", "impatient",
     "LIBRARY", ["VIVIAN"], "Vivian checks her watch",
     "close-up")
shot(sc, "NOAH", "Why me?",
     "Почему я?", "quiet",
     "LIBRARY", ["NOAH"], "Noah leans back in the armchair",
     "medium shot", dur=3)
shot(sc, "VIVIAN", "Because everyone else in this hotel either works for my board or wants something from me.",
     "Потому что все остальные в этом отеле либо работают на мой совет, либо чего-то от меня хотят.", "honest, weary",
     "LIBRARY", ["VIVIAN"], "Vivian finally looks at him",
     "close-up")
shot(sc, "NOAH", "And I don't?",
     "А я не хочу?", "teasing",
     "LIBRARY", ["NOAH"], "Noah tilts his head",
     "close-up", dur=3)
shot(sc, "VIVIAN", "You fix clocks. You don't look like a man who wants anything.",
     "Вы чините часы. Вы не похожи на человека, которому что-то нужно.", "dry",
     "LIBRARY", ["VIVIAN"], "Vivian looks him over from head to toe",
     "medium close-up")
shot(sc, "NOAH", "You'd be surprised.",
     "Вы бы удивились.", "small smile",
     "LIBRARY", ["NOAH"], "Noah turns the water glass slowly on the table",
     "close-up", dur=3)
shot(sc, "VIVIAN", "There are rules.",
     "Есть правила.", "firm",
     "LIBRARY", ["VIVIAN"], "Vivian slides a handwritten page across the table",
     "top-down shot of the table", dur=3)
shot(sc, "VIVIAN", "Rule one. This is a contract. Not a marriage.",
     "Правило первое. Это контракт. Не брак.", "firm",
     "LIBRARY", ["VIVIAN"], "Vivian holds up one finger",
     "close-up")
shot(sc, "VIVIAN", "Rule two. No questions about the past. Mine or yours.",
     "Правило второе. Никаких вопросов о прошлом. Ни о моём, ни о вашем.", "firm",
     "LIBRARY", ["VIVIAN"], "Vivian holds up a second finger",
     "close-up")
shot(sc, "VIVIAN", "Rule three. In public, we're in love. In private, we're strangers.",
     "Правило третье. На людях мы влюблены. Наедине мы чужие.", "cool",
     "LIBRARY", ["VIVIAN"], "Vivian holds up a third finger",
     "close-up")
shot(sc, "NOAH", "And rule four?",
     "А правило четвёртое?", "curious",
     "LIBRARY", ["NOAH"], "Noah reads the page",
     "close-up", dur=3)
shot(sc, "VIVIAN", "There is no rule four.",
     "Четвёртого правила нет.", "dismissive",
     "LIBRARY", ["VIVIAN"], "Vivian closes the laptop",
     "medium close-up", dur=3)
shot(sc, "NOAH", "There is now. Rule four is mine.",
     "Теперь есть. Четвёртое правило моё.", "gentle but firm",
     "LIBRARY", ["NOAH"], "Noah picks up her pen and writes a line at the bottom of the page",
     "close-up on his hand writing, then his face")
shot(sc, "VIVIAN", "I'm listening.",
     "Слушаю.", "guarded",
     "LIBRARY", ["VIVIAN"], "Vivian crosses her legs and waits",
     "medium close-up", dur=3)
shot(sc, "NOAH", "You never lie to me. About anything. Even when it's easier.",
     "Вы никогда мне не лжёте. Ни в чём. Даже когда так проще.", "serious, warm",
     "LIBRARY", ["NOAH"], "Noah meets her eyes and holds the look",
     "slow push-in to close-up")
shot(sc, "VIVIAN", "That's it? No money clause? No lawyer?",
     "И всё? Никаких условий по деньгам? Никакого юриста?", "surprised",
     "LIBRARY", ["VIVIAN"], "Vivian frowns, searching for the catch",
     "close-up")
shot(sc, "NOAH", "I'll take the money. But rule four isn't negotiable.",
     "Деньги я возьму. Но четвёртое правило не обсуждается.", "calm",
     "LIBRARY", ["NOAH"], "Noah slides the page back to her",
     "medium shot")
shot(sc, None, "", "", "", "LIBRARY", ["VIVIAN"],
     "Vivian studies him in silence, the fire crackling, her expression softening a little",
     "close-up, firelight flickering", dur=3)
shot(sc, "VIVIAN", "Fine. No lies.",
     "Хорошо. Никакой лжи.", "quiet",
     "LIBRARY", ["VIVIAN"], "Vivian nods once",
     "close-up", dur=3)
shot(sc, "NARRATOR", "He signed with an old fountain pen. She never looked at the name.",
     "Он расписался старой перьевой ручкой. Она так и не взглянула на имя.", "slow, meaningful",
     "LIBRARY", ["NOAH", "VIVIAN"],
     "Close-up of Noah's hand signing with an antique fountain pen while Vivian looks at her phone instead",
     "insert close-up, shallow focus on the pen nib")
shot(sc, None, "", "", "", "LIBRARY", ["VIVIAN"],
     "Vivian signs below his signature with one decisive stroke",
     "insert close-up on the page", dur=3)
shot(sc, "VIVIAN", "Congratulations, Noah. You're about to be a very rich man.",
     "Поздравляю, Ноа. Скоро вы станете очень богатым человеком.", "dry, a hint of relief",
     "LIBRARY", ["VIVIAN"], "Vivian stands up and offers her hand for a handshake",
     "medium shot")
shot(sc, "NOAH", "Money was never the hard part. Midnight is.",
     "Деньги никогда не были трудной частью. Трудная часть — полночь.", "quiet, cryptic",
     "LIBRARY", ["NOAH", "VIVIAN"], "Noah shakes her hand and holds it a second too long",
     "close two-shot on the handshake, then his face")

# --- Scene 5. Ballroom, 11:40 PM ----------------------------------------------
sc = 5
shot(sc, None, "", "", "", "BALLROOM_LATE", ["OFFICIANT"],
     "Half the guests are gone; the officiant waits at the altar and checks his pocket watch",
     "wide establishing, slow push-in", dur=4)
shot(sc, "OFFICIANT", "Ms. Hale, I'm told there's been a change of groom?",
     "Мисс Хейл, мне сказали, что жених поменялся?", "gentle, slightly amused",
     "BALLROOM_LATE", ["OFFICIANT", "VIVIAN"], "Vivian arrives at the altar, still in her gown",
     "medium two-shot")
shot(sc, "VIVIAN", "There's been a change of everything. Please begin.",
     "Поменялось всё. Пожалуйста, начинайте.", "steady",
     "BALLROOM_LATE", ["VIVIAN"], "Vivian takes her place at the altar",
     "medium close-up")
shot(sc, None, "", "", "", "BALLROOM_LATE", ["NOAH"],
     "Noah walks down the aisle in his navy work jacket; the remaining guests whisper and stare",
     "tracking shot in front of him", dur=5)
shot(sc, None, "", "", "", "BALLROOM_LATE", ["JULIAN"],
     "Julian appears in the ballroom doorway holding a glass of whiskey, leaning on the frame, amused",
     "wide from the altar, slow zoom", dur=3)
shot(sc, "JULIAN", "The janitor? Vivian, that's desperate. Even for you.",
     "Уборщик? Вивиан, это отчаяние. Даже для тебя.", "laughing, cruel",
     "BALLROOM_LATE", ["JULIAN"], "Julian raises his glass in a mock toast",
     "medium shot")
shot(sc, "NOAH", "Clock repair, actually. Janitors are better paid.",
     "Вообще-то, ремонт часов. Уборщикам платят больше.", "calm, not turning around",
     "BALLROOM_LATE", ["NOAH"], "Noah answers without turning his head",
     "close-up from behind his shoulder")
shot(sc, None, "", "", "", "BALLROOM_LATE", ["JULIAN"],
     "A few guests chuckle; Julian's smile tightens",
     "medium close-up on Julian, guests out of focus", dur=3)
shot(sc, "JULIAN", "Eighteen minutes to midnight. Varrick's lawyers are already upstairs.",
     "Восемнадцать минут до полуночи. Юристы Varrick уже наверху.", "threatening",
     "BALLROOM_LATE", ["JULIAN"], "Julian taps his gold watch",
     "close-up")
shot(sc, "VIVIAN", "Then they can be our witnesses.",
     "Тогда они будут нашими свидетелями.", "icy",
     "BALLROOM_LATE", ["VIVIAN"], "Vivian doesn't even look at Julian",
     "close-up", dur=3)
shot(sc, "OFFICIANT", "We are gathered here, rather late, to join these two people in marriage.",
     "Мы собрались здесь, довольно поздно, чтобы соединить этих двоих узами брака.", "formal, warm",
     "BALLROOM_LATE", ["OFFICIANT", "VIVIAN", "NOAH"], "The officiant opens his book; Vivian and Noah stand facing each other",
     "wide symmetrical shot under the flower arch")
shot(sc, "OFFICIANT", "Do you, Vivian Hale, take this man as your husband?",
     "Берёте ли вы, Вивиан Хейл, этого мужчину в мужья?", "formal",
     "BALLROOM_LATE", ["OFFICIANT"], "The officiant turns to Vivian",
     "medium close-up")
shot(sc, "VIVIAN", "I do.",
     "Да.", "a beat of hesitation, then firm",
     "BALLROOM_LATE", ["VIVIAN"], "Vivian pauses, glances at Noah, then answers",
     "extreme close-up", dur=3)
shot(sc, "OFFICIANT", "And do you, Noah, take this woman as your wife?",
     "А вы, Ноа, берёте ли эту женщину в жёны?", "formal",
     "BALLROOM_LATE", ["OFFICIANT"], "The officiant turns to Noah",
     "medium close-up")
shot(sc, "NOAH", "I do. Rule four.",
     "Да. Правило четвёртое.", "sincere, looking at her",
     "BALLROOM_LATE", ["NOAH"], "Noah looks straight into Vivian's eyes",
     "close-up", dur=3)
shot(sc, "VIVIAN", "Rule four.",
     "Правило четвёртое.", "whisper",
     "BALLROOM_LATE", ["VIVIAN"], "Vivian whispers it back, almost smiling",
     "extreme close-up", dur=3)
shot(sc, "OFFICIANT", "Then by the power vested in me, I pronounce you husband and wife.",
     "Тогда властью, данной мне, объявляю вас мужем и женой.", "warm, ceremonial",
     "BALLROOM_LATE", ["OFFICIANT", "VIVIAN", "NOAH"], "The officiant closes his book with a smile",
     "wide shot")
shot(sc, None, "", "", "", "LOBBY_MIDNIGHT", [],
     "In the empty lobby the giant brass clock's hands jump from two minutes to twelve to exactly twelve and the pendulum starts swinging",
     "close-up on the clock face", dur=4)
shot(sc, None, "", "", "", "BALLROOM_LATE", [],
     "A deep chime echoes through the hotel; guests in the ballroom turn toward the sound",
     "wide, slight camera shake with the chime", dur=3)
shot(sc, "VIVIAN", "You fixed it.",
     "Вы их починили.", "stunned, soft",
     "BALLROOM_LATE", ["VIVIAN"], "Vivian turns from the doorway back to Noah, wide-eyed",
     "close-up", dur=3)
shot(sc, "NOAH", "I said, give me till midnight.",
     "Я же сказал: дайте мне время до полуночи.", "warm smile",
     "BALLROOM_LATE", ["NOAH"], "Noah smiles for the first time fully",
     "close-up")
shot(sc, None, "", "", "", "BALLROOM_LATE", ["JULIAN"],
     "In the doorway Julian's smile is gone; his phone rings, he looks at the screen and steps out",
     "medium shot, rack focus to the phone", dur=4)
shot(sc, "NARRATOR", "The clock struck twelve. Vivian Hale was a married woman. And Hale Logistics was still hers.",
     "Часы пробили двенадцать. Вивиан Хейл стала замужней женщиной. И Hale Logistics всё ещё принадлежала ей.",
     "satisfied",
     "BALLROOM_LATE", ["VIVIAN", "NOAH"], "Vivian and Noah stand under the chandelier, not touching, as the guests applaud hesitantly",
     "slow crane up and back")

# --- Scene 6. Street, 12:20 AM ------------------------------------------------
sc = 6
shot(sc, None, "", "", "", "STREET", [],
     "A black limousine waits at the curb in the rain; a doorman holds an umbrella",
     "wide establishing", dur=3)
shot(sc, "VIVIAN", "My driver will take you home. We'll talk about the paperwork tomorrow.",
     "Мой водитель отвезёт вас домой. О бумагах поговорим завтра.", "polite, distant again",
     "STREET", ["VIVIAN_COAT", "NOAH"], "They stand under the canopy, a careful distance between them",
     "medium two-shot")
shot(sc, "NOAH", "I'll walk. I like the rain.",
     "Я пройдусь. Я люблю дождь.", "easy",
     "STREET", ["NOAH"], "Noah looks out at the wet street",
     "close-up, rain bokeh")
shot(sc, "VIVIAN", "Noah. Thank you. I mean it.",
     "Ноа. Спасибо. Правда.", "sincere, a little awkward",
     "STREET", ["VIVIAN_COAT"], "Vivian hesitates by the open car door",
     "close-up")
shot(sc, "NOAH", "No lies. I know.",
     "Никакой лжи. Я знаю.", "gentle",
     "STREET", ["NOAH"], "Noah nods",
     "close-up", dur=3)
shot(sc, None, "", "", "", "STREET", ["VIVIAN_COAT"],
     "Vivian gets into the limousine; through the rain-streaked window she looks back at him",
     "shot through the wet car window", dur=4)
shot(sc, None, "", "", "", "STREET", ["NOAH"],
     "The limousine pulls away; Noah stands alone under the canopy with his hands in his jacket pockets",
     "wide, static", dur=4)
shot(sc, None, "", "", "", "STREET", ["NOAH"],
     "A long black luxury sedan glides up and stops right in front of him; the rear door opens",
     "low angle on the sedan wheels and wet asphalt, tilt up", dur=4)
shot(sc, "DRIVER", "Good evening, Mr. Ashford. Your father has been waiting all night.",
     "Добрый вечер, мистер Эшфорд. Ваш отец ждёт вас весь вечер.", "respectful",
     "STREET", ["DRIVER", "NOAH"], "The chauffeur holds the door and bows his head slightly",
     "medium two-shot")
shot(sc, "NOAH", "Tell him I found her, Thomas.",
     "Скажи ему, что я её нашёл, Томас.", "quiet",
     "STREET", ["NOAH"], "Noah steps toward the car",
     "close-up", dur=3)
shot(sc, "DRIVER", "The Hale girl? The one Varrick is after?",
     "Девушку Хейл? Ту, за которой охотится Varrick?", "surprised",
     "STREET", ["DRIVER"], "The chauffeur raises his eyebrows",
     "close-up", dur=3)
shot(sc, "NOAH", "Not anymore. Now she's my wife.",
     "Уже нет. Теперь она моя жена.", "quiet steel",
     "STREET", ["NOAH"], "Noah gets into the back seat",
     "close-up through the open door")
shot(sc, None, "", "", "", "STREET", [],
     "The sedan's rear window closes, reflecting the hotel lights, and the car drives off into the rain",
     "close-up on the window, then wide as it leaves", dur=4)
shot(sc, "NARRATOR", "Ashford and Rowe. The bank that holds every loan Hale Logistics has ever taken.",
     "Ashford & Rowe. Банк, у которого все кредиты Hale Logistics.", "revealing",
     "BAR", ["JULIAN"], "Inside the hotel bar Julian listens to a call, his face falling",
     "slow push-in on Julian")
shot(sc, "NARRATOR", "Vivian had just married the one man Julian Price never saw coming.",
     "Вивиан только что вышла замуж за единственного человека, которого Джулиан Прайс не ждал.", "satisfied",
     "BAR", ["JULIAN"], "Julian slowly lowers the phone and stares at nothing",
     "close-up")

# --- Scene 7. Host / moral ----------------------------------------------------
sc = 7
shot(sc, "NARRATOR", "Okay, let's talk about this for a second.",
     "Так, давайте об этом поговорим.", "friendly, conversational",
     "STUDIO", ["HOST"], "The host leans toward the microphone and smiles at the camera",
     "medium shot, talking avatar")
shot(sc, "NARRATOR", "Julian thought the most powerful man in the room was the one in the best suit.",
     "Джулиан думал, что самый влиятельный человек в зале тот, у кого лучший костюм.", "thoughtful",
     "STUDIO", ["HOST"], "The host gestures with one hand",
     "medium close-up, talking avatar")
shot(sc, "NARRATOR", "But real strength doesn't shout. It fixes what everyone else gave up on.",
     "Но настоящая сила не кричит. Она чинит то, на что все остальные махнули рукой.", "warm, sincere",
     "STUDIO", ["HOST"], "The host taps the desk gently",
     "close-up, talking avatar")
shot(sc, "NARRATOR", "Vivian made three rules. Noah made one. Only one of them will be broken.",
     "Вивиан придумала три правила. Ноа одно. Нарушено будет только одно из них.", "teasing",
     "STUDIO", ["HOST"], "The host raises an eyebrow",
     "medium close-up, talking avatar")
shot(sc, "NARRATOR", "Which one do you think it is? Tell me in the comments.",
     "Как думаете, какое? Напишите в комментариях.", "playful",
     "STUDIO", ["HOST"], "The host points at the camera",
     "medium close-up, talking avatar")
shot(sc, "NARRATOR", "And subscribe, because next time Vivian finds out who she really married.",
     "И подписывайтесь, потому что в следующей серии Вивиан узнает, за кого на самом деле вышла замуж.", "upbeat",
     "STUDIO", ["HOST"], "The host smiles and waves",
     "medium shot, talking avatar")

SCENES = {
    1: ("Холодное открытие", "ночь, отель The Calloway"),
    2: ("Сорванная свадьба", "бальный зал, 20:00"),
    3: ("Часовщик в лобби", "лобби, 20:40"),
    4: ("Контракт и правила", "библиотека-бар, 21:05"),
    5: ("Свадьба в полночь", "бальный зал, 23:40"),
    6: ("Кто такой Ноа", "вход в отель, 00:20"),
    7: ("Мораль от ведущего", "студия ведущего"),
}

NAMES_RU = {"VIVIAN": "Вивиан", "NOAH": "Ноа", "JULIAN": "Джулиан", "NARRATOR": "Рассказчик",
            "OFFICIANT": "Регистратор", "DRIVER": "Шофёр Томас"}


def duration(s):
    if s["dur"]:
        return s["dur"]
    words = len(s["en"].split())
    return max(3, min(8, math.ceil(words / 2.6 + 1.2)))


def prompt(s):
    parts = [STYLE, f"Setting: {LOC[s['loc']]}."]
    if s["chars"]:
        parts.append("Characters: " + "; ".join(CHAR[c] for c in s["chars"]) + ".")
    parts.append(f"Action: {s['action']}.")
    parts.append(f"Camera: {s['camera']}.")
    if s["speaker"] and s["speaker"] != "NARRATOR":
        who = CHAR[s["speaker"] if s["speaker"] not in ("VIVIAN", "NOAH") else
                   next((c for c in s["chars"] if c.startswith(s["speaker"])), s["speaker"])].split(",")[0]
        parts.append(f'{who} says, {s["tag"]}: "{s["en"]}" Natural lip movement matching the line.')
    elif s["speaker"] == "NARRATOR" and s["loc"] == "STUDIO":
        parts.append(f'The host says, {s["tag"]}: "{s["en"]}" Natural lip movement.')
    else:
        parts.append("Nobody speaks on camera; the narration is added as voice-over.")
    parts.append(NEG)
    return " ".join(parts)


shots = []
t = 0.0
for i, s in enumerate(S, 1):
    d = duration(s)
    rec = dict(id=f"S{i:03d}", scene=s["scene"], start=round(t, 1), duration=d,
               speaker=s["speaker"], line=s["en"], line_ru=s["ru"], delivery=s["tag"],
               voice=VOICES[s["speaker"]][0] if s["speaker"] else None,
               voice_id=VOICES[s["speaker"]][1] if s["speaker"] else None,
               voice_text=(f"[{s['tag']}] {s['en']}" if s["speaker"] else ""),
               prompt=prompt(s))
    shots.append(rec)
    t += d

total = t
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "shots.json").write_text(json.dumps(dict(
    title="The Midnight Contract — Episode 1", total_seconds=round(total, 1),
    characters=CHAR, locations=LOC, voices={k: dict(name=v[0], voice_id=v[1]) for k, v in VOICES.items()},
    shots=shots), ensure_ascii=False, indent=2))


def fmt(sec):
    return f"{int(sec // 60)}:{int(sec % 60):02d}"


md = [f"# «The Midnight Contract» — серия 1. Покадровый сценарий",
      "",
      f"Всего кадров: {len(shots)}. Длина по сумме кадров: {fmt(total)} (≈{total/60:.1f} мин).",
      "Одна реплика — один кадр 3–8 секунд. Реплики на английском, перевод в скобках — только для проверки.",
      "Промт кадра — для Kling 4.0 / Veo 3.1 / Seedance, вставлять целиком. Персонажей подключать референсами из `characters.md`.",
      ""]
cur = None
for r in shots:
    if r["scene"] != cur:
        cur = r["scene"]
        name, where = SCENES[cur]
        md += [f"## Сцена {cur}. {name} ({where})", ""]
    head = f"### {r['id']} · {fmt(r['start'])} · {r['duration']} с"
    md.append(head)
    if r["speaker"]:
        md.append(f"**{NAMES_RU[r['speaker']]}** ({r['voice']}), *{r['delivery']}*: \"{r['line']}\"  ")
        md.append(f"_({r['line_ru']})_")
    else:
        md.append("_Без реплик (музыка и звуки)._")
    md += ["", "```", r["prompt"], "```", ""]
(OUT / "script.md").write_text("\n".join(md))

# voice-over table per speaker, ready for ElevenLabs
vo = ["# Реплики для озвучки ElevenLabs", "",
      "Файл называть по номеру кадра: `S012_julian.mp3`. Модель eleven_v4, в квадратных скобках — подсказка интонации.", ""]
for key in ["VIVIAN", "NOAH", "JULIAN", "NARRATOR", "OFFICIANT", "DRIVER"]:
    rows = [r for r in shots if r["speaker"] == key]
    vo += [f"## {NAMES_RU[key]} — {VOICES[key][0]} (`{VOICES[key][1]}`), реплик: {len(rows)}", ""]
    for r in rows:
        vo.append(f"- `{r['id']}` {r['voice_text']}")
    vo.append("")
(OUT / "voice-lines.md").write_text("\n".join(vo))

print(len(shots), fmt(total), {k: sum(1 for r in shots if r['speaker'] == k) for k in VOICES})
print(sum(len(r['line'].split()) for r in shots), "words")
