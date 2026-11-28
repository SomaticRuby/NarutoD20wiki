"""Core rules (from the d20 Modern Core Rulebook, which Naruto d20 is built on) rewritten for readers new to both
games, with Naruto d20's changes already applied. Summaries in our own words; "pg" is the d20 Modern page.
Sections: {"t", "pg", "b": [paragraphs], "tbl"?}. [[Target]] / [[Target|label]] are links; **x** is bold."""
import d20m_content1 as C1, d20m_content4 as C4

def sec(pages, title):
    for P in pages:
        for s in P["s"]:
            if s["t"] == title:
                return {"t": s["t"], "pg": s["pg"], "b": list(s["b"]), **({"tbl": s["tbl"]} if s.get("tbl") else {})}
    raise KeyError(title)
c1 = lambda t: sec(C1.PAGES, t)
c4 = lambda t: sec(C4.PAGES, t)

def with_body(s, b=None, add=None, t=None):
    s = dict(s)
    if b is not None: s["b"] = b
    if add: s["b"] = s["b"] + add
    if t: s["t"] = t
    return s

# ------------------------------------------------------------------ How to Play (new first page of chapter 1)
HOW_INTRO = ("New to tabletop roleplaying, or to games built on the d20 System? Start here. This page explains the handful of ideas "
             "every other page of this wiki takes for granted. Naruto d20 is a fan-made game set in the world of Naruto, built on top of the "
             "d20 Modern Roleplaying Game; the rules on this page come from that game, with Naruto d20's changes already applied.")
HOW = [
 {"t": "What Playing Looks Like", "pg": None, "b": [
   "A group of players each create and play one character, usually a shinobi (ninja) of one of the hidden villages. One more person, the **Game Master (GM)**, describes the world, plays everyone else, and decides how the rules apply. Play is a conversation: the GM describes a situation, players say what their characters do, and dice decide the outcome when it is uncertain.",
   "**Dice** are written as a number of dice, the letter d, and the number of sides: 1d20 is one twenty-sided die, 2d6 is two six-sided dice added together, and 2d6+3 adds 3 to that total. The game uses d4, d6, d8, d10, d12 and d20 dice; d% means rolling two d10s to get a number from 1 to 100."]},
 with_body(c1("The Core Mechanic"), t="The Basic Roll", b=[
   "Whenever a character tries something whose outcome is uncertain, roll **1d20**, add any **modifiers** (bonuses and penalties from the character's abilities, training and circumstances), and compare the total to a target number. Meeting or beating the target is a success.",
   "The target is usually a **Difficulty Class (DC)** set by the task (DC 10 is easy, 15 is moderate, 20 is hard, 25 and up is very hard) or, for an attack, the opponent's **Defense**. Most rolls in the game work this way: attack rolls, skill checks, ability checks, saving throws, and Naruto d20's [[Learn]] checks for mastering techniques. Other dice only measure results, such as how much damage a hit deals."]),
 with_body(c1("Ability Scores"), b=[
   "Every character has six ability scores, typically from 3 to 18 for ordinary people (10 or 11 is average): **Strength** (Str, physical power), **Dexterity** (Dex, agility and reflexes), **Constitution** (Con, health and stamina), **Intelligence** (Int, reasoning and memory), **Wisdom** (Wis, awareness and willpower) and **Charisma** (Cha, force of personality).",
   "Each score gives a **modifier** that is added to rolls using that ability: subtract 10 from the score and halve the result, rounding down. A score of 10–11 gives +0, 12–13 gives +1, 14–15 gives +2, 16–17 gives +3, 18–19 gives +4, and 8–9 gives −1. Rules usually mention the modifier rather than the score.",
   "In Naruto d20, scores are usually bought with points rather than rolled; see [[Character Creation]]. Every character adds 1 point to an ability score of their choice at every fourth level (4th, 8th, 12th, 16th and 20th)."]),
 {"t": "Checks, Saves and Opposed Rolls", "pg": 47, "b": [
   "A **skill check** is 1d20 + ranks in the skill + the skill's ability modifier; see [[Skills]]. An **ability check** is 1d20 + an ability modifier, for tasks no skill covers, such as forcing open a door (Strength). In an **opposed check**, two characters roll and the higher total wins (for example, one character's Hide check against another's Spot check).",
   "A **saving throw** (save) is a roll to resist something harmful, such as a poison or a technique. There are three: **Fortitude** (toughness, Con), **Reflex** (dodging, Dex) and **Will** (mental resistance, Wis). Each is 1d20 + the character's base save bonus from its class + the ability modifier, against the effect's DC."]},
 with_body(c1("Taking 10, Taking 20 and Aid Another"), b=[
   "**Taking 10:** when not threatened or distracted, a character can skip the roll and count it as a 10.",
   "**Taking 20:** with plenty of time, no threat, and no penalty for failing, a character can count the roll as a 20. This means trying over and over until it works, so it takes about twenty times as long.",
   "**Aid another:** a helper makes the same check against DC 10; on a success, the main character gets +2 on their check.",
   "Naruto d20 exceptions: [[Learn]] checks can be taken 10 on but never taken 20, and nobody can aid another to perform or identify a technique, apart from a few exceptions such as summoning."]),
 with_body(c1("Level-Dependent Benefits"), t="Levels and Experience", b=[
   "Characters improve by earning **experience points (XP)** for overcoming challenges, and every so often gain a **level**. A character's total level, from 1st to 20th (and beyond, with the [[Epics]] rules), measures overall power.",
   "Reaching each new level takes 1,000 XP times the current level more than the last: 1,000 XP for 2nd level, 3,000 for 3rd, 6,000 for 4th, 10,000 for 5th, and so on. A character can only go up one level at a time; any XP beyond that is lost.",
   "Character level sets the maximum ranks in skills (level + 3), when feats are gained (1st level, then 3rd, 6th, 9th, 12th, 15th and 18th) and when ability scores increase (every fourth level). The GM's side of awarding XP is described under [[Experience Awards]]."]),
 with_body(c1("Class Statistics"), t="Classes", b=[
   "A **class** is a character's training. Each level is taken in a class, and each class has a table giving, level by level: **base attack bonus** (added to attack rolls), **base save bonuses** (added to Fortitude, Reflex and Will saves), a **Defense bonus**, a **Reputation bonus**, and **class features** (special abilities, talents and bonus feats). Each class also lists its **Hit Die** (the die rolled for hit points each level, plus the Constitution modifier; at 1st level the character gets the maximum), its class skills and skill points, and its action points.",
   "A base attack bonus of +6 or more grants extra attacks when making a full attack, each at −5 from the one before: +6/+1, +11/+6/+1, and so on.",
   "Everyone starts in one of six **basic classes**: [[Strong Hero]], [[Fast Hero]], [[Tough Hero]], [[Smart Hero]], [[Dedicated Hero]] and [[Charismatic Hero]], each with ten levels. Later, characters who meet the requirements can take [[Advanced and Prestige Classes|advanced and prestige classes]] that represent specialized shinobi roles."]),
 with_body(c1("Multiclass Characters"), t="Multiclassing"),
 with_body(c1("Action Points"), b=[
   "**Action points** let a hero beat the odds. After rolling a d20 but before learning the result, a character can spend one action point to add 1d6 to an attack roll, skill check, ability check, level check or saving throw (one point per roll). Some talents and class abilities cost an action point to use instead.",
   "In Naruto d20, a character can also spend an action point to gain 1d6 temporary chakra for 1 minute, and can spend them on [[Learn]] checks; see [[Other Combat Rules]]. Every basic class gives 5 + one-half the character's level in that class (rounded down) action points each time the character gains a level in it."]),
 c1("Reputation"),
 with_body(c1("Allegiances"), b=[
   "An optional roleplaying rule. A character may choose up to three allegiances, ranked by importance: a person or group, an organization (such as their village), a nation, a belief system, or an ethical or moral philosophy. A character needs Intelligence and Wisdom of 3 or more to hold allegiances, can drop one at any time, but can only take new ones on gaining a level.",
   "Allegiances can give a +2 bonus on Charisma-based checks with others who share them, and the GM can take an allegiance away from a character who acts against it."]),
 {"t": "Where to Go Next", "pg": None, "b": [
   "To make a character, follow [[Character Creation]]. The rules that make Naruto d20 different are on [[Basic Game Mechanics]] and [[Chakra]], and shinobi abilities are in the [[Techniques]] chapter. When a fight starts, see [[Combat]], [[Combat Maneuvers and Modifiers]], [[Injury, Death and Healing]] and [[Conditions]]."]},
]

# ------------------------------------------------------------------ Combat
COMBAT_INTRO = ("How a fight runs, turn by turn. Naruto d20 keeps the d20 Modern combat rules and adds new action types for "
                "techniques and a few rule changes, all included below. For situational bonuses and special moves such as "
                "grappling, see [[Combat Maneuvers and Modifiers]].")
COMBAT_A = [
 with_body(c4("Combat Statistics"), b=[
   "**Attack roll:** 1d20 + base attack bonus + Strength modifier (melee attacks) or Dexterity modifier (ranged attacks) + size modifier. If the total equals or beats the target's Defense, the attack hits and deals damage. A natural 20 (the die shows 20) always hits; a natural 1 always misses.",
   "**Defense:** how hard a character is to hit: 10 + Dexterity modifier + class Defense bonus + armor bonus + size modifier + other modifiers. A **touch attack** (one that only needs to make contact) ignores armor and natural armor. A **flat-footed** character, one who hasn't acted yet in the fight, loses the Dexterity bonus to Defense.",
   "**Hit points (hp)** measure how much punishment a character can take; see [[Injury, Death and Healing]]. Saving throws are explained in [[Checks, Saves and Opposed Rolls]]; Naruto d20 adds when a creature may make a Reflex save, and how different kinds of bonuses stack, under [[Other Combat Rules]]."]),
 with_body(c4("Actions in a Round"), t="The Combat Round", b=[
   "Combat is played in **rounds** of 6 seconds, during which everyone takes one **turn**. On a turn, a character can take an **attack action** and a **move action** (in either order), or two move actions, or one **full-round action**, plus any number of **free actions** the GM allows.",
   "**Attack actions** include making one attack and using most skills and feats. **Move actions** include moving up to the character's speed, drawing a weapon and standing up. **Full-round actions** include a **full attack** (all the attacks a high base attack bonus allows), a charge and running. A **5-foot step** (moving one square without provoking attacks of opportunity) is allowed in any round in which the character doesn't otherwise move. Reactions such as saving throws take no time.",
   "Naruto d20 adds instant, swift and quickened actions, mostly used for techniques, and changes readied actions. They are described next."]),
]
COMBAT_B = [
 c4("Initiative and Surprise"),
 c4("Attacks of Opportunity"),
 with_body(c4("Movement, Size and Reach"), add=[
   "Optional rule in Naruto d20: a creature with long reach cannot attack past a creature or object standing in the way unless it is at least twice as tall (see the optional rules box below)."]),
 with_body(c4("Running"), add=[
   "Optional rule in Naruto d20: heroic characters can run at five times their speed instead of four (four times when encumbered); see the box below."]),
]
COMBAT_C = [
 with_body(c4("Delay and Ready"), b=[
   "**Delay:** choose to act later in the round; the character's place in the initiative order moves to the point where it acts.",
   "**Ready:** prepare an action and name a trigger (\"I throw a kunai if anyone comes through the door\"). If the trigger happens before the character's next turn, the action takes place immediately, just before the trigger. In Naruto d20 a character can ready a free, swift, move, attack or full-round action, but readying always uses up an attack or full-round action (see [[Actions]] above). The character's place in the initiative order moves to the point where it acted."]),
]

# ------------------------------------------------------------------ Maneuvers
MAN_INTRO = ("Situational modifiers and special moves used in [[Combat]]. Many taijutsu techniques and feats build on these, "
             "so it helps to know how the basic versions work.")
MAN = [
 c4("Cover"),
 with_body(c4("Concealment"), add=["Many techniques, such as those that create mist or smoke, give concealment using these values."]),
 with_body(c4("Flanking and Other Modifiers"), b=[c4("Flanking and Other Modifiers")["b"][0].replace(" The core book collects these in a table of attack-roll modifiers.", "")], add=["Attackers flanking a character who has lost (or covers) one eye get an extra +1; see [[Other Combat Rules]]."]),
 c4("Helpless Defenders and Coup de Grace"),
 with_body(c4("Charge"), add=["A [[Staggered]] character can't charge."]),
 with_body(c4("Fighting Defensively and Total Defense"), add=["Characters with ranks in [[Tumble (Dex)|Tumble]] get a larger Defense bonus when fighting defensively."]),
 with_body(c4("Two-Weapon Fighting"), add=["Naruto d20 adds related feats such as [[Two-Weapon Defense]] and [[Oversized Two-Weapon Fighting]]."]),
 with_body(c4("Unarmed Attacks"), add=["Naruto d20 has an optional rule for lethal unarmed damage ([[Unarmed Lethal Damage Variant]]), and unarmed fighting is improved by the [[Taijutsu (Str)|Taijutsu]] skill and taijutsu techniques."]),
 with_body(c4("Aid Another"), add=["Nobody can aid another to perform or identify a technique, apart from a few exceptions such as summoning."]),
 c4("Bull Rush and Overrun"),
 c4("Trip"),
 c4("Disarm"),
 with_body(c4("Grapple"), add=["Naruto d20 has its own [[Improved Grapple]] feat and many grappling techniques."]),
 with_body(c4("Feint"), add=["The [[Improved Feint]] feat makes feinting faster."]),
 with_body(c4("Attacking Objects"), add=["Naruto d20's extra energy types treat hardness differently: wind deals normal damage to objects, earth and water deal one-quarter, and holy deals none (see [[Energy Damage]])."]),
 with_body(c4("Critical Hits"), add=["Feats such as [[Power Critical]] improve critical hits."]),
 with_body(c4("Thrown and Splash Weapons"), add=["These rules cover shuriken, kunai and explosive tags; see [[Weapons]] and [[Explosives]]."]),
]

# ------------------------------------------------------------------ Injury
INJ_INTRO = "What happens as characters take damage, how they die, and how they recover."
INJ = [
 c4("Hit Points and Effects of Damage"),
 with_body(c4("Massive Damage"), b=[
   "A single, devastating blow can drop a character no matter how many hit points it has left. In Naruto d20, characters have no massive damage threshold; when an effect calls for a massive damage save, it is a Fortitude save (DC 15), and a character who fails drops to −1 hit points and is dying. Creatures immune to critical hits are immune to this."]),
 c4("Nonlethal Damage"),
 c4("Disabled"),
 with_body(c4("Dying and Stabilizing"), add=["In Naruto d20, a character who drops to −1 hit points and starts dying can immediately make a Fortitude save (DC 15) to stay conscious, though helpless."]),
 with_body(c4("Healing"), add=["Characters also recover chakra and encounter-based abilities by resting; see [[Chakra]] and short rests under [[Other Combat Rules]]. Medical ninjutsu and the [[Treat Injury (Wis) [New Use]|Treat Injury]] skill heal faster."]),
]

# ------------------------------------------------------------------ Conditions
COND_INTRO = ("Conditions are lasting effects, such as being stunned or knocked prone, that techniques, attacks and hazards impose. "
              "If more than one condition applies, use them all where possible; if they contradict each other, use the most severe.")

# ------------------------------------------------------------------ Hazards
HAZ_INTRO = ("Dangers of the world outside combat: fire, extreme weather, falling, poison and more. Several techniques "
             "use these rules, for example by setting targets on fire or choking them.")
HAZ = [c4(s["t"]) for s in C4.PAGES[3]["s"]]
HAZ = [with_body(s, add=["Jumping down on purpose is easier: a successful [[Jump (Str)|Jump]] check reduces falling damage as if the fall were 20 feet shorter."]) if s["t"] == "Falling" else s for s in HAZ]
HAZ = [with_body(s, add=["Naruto d20 adds its own poisons and the [[Craft Poisons]] and [[Resist Poison]] feats."]) if s["t"] == "Poison" else s for s in HAZ]

# ------------------------------------------------------------------ Wealth (goes into the Equipment page)
WEALTH_INTRO = ("Naruto d20 doesn't track money directly. Instead, each character has a **Wealth bonus** that represents their buying power, "
                "and every item has a **purchase DC**. The rules below explain how buying works; for converting purchase DCs to ryo, "
                "see [[Game Mastering]].")
WEALTH = [
 c1("The Wealth Check"),
 with_body(c1("Starting Wealth"), b=["A new 1st-level character's Wealth bonus is 2d4 + the bonus from their starting occupation (see [[Character Creation]] and [[Starting Occupations]]). A good plan is to buy everything with a purchase DC at or below your Wealth bonus first (these cost nothing; see below), then work down from the most expensive item you want."]),
 c1("Losing Wealth"),
 c1("Regaining Wealth and Wealth Awards"),
 with_body(c1("Restricted Objects and Licenses"), add=["Items in this wiki show restrictions in the same way, for example \"+2 (Res)\"."]),
 with_body(c1("Purchase DCs and Wealth by Level"), t="Wealth by Level and Pricing New Items"),
 with_body(c1("Mastercraft Items"), add=["Naruto d20 adds its own item-creation feats, such as [[Master Craftsman]]."]),
 with_body(c1("Carrying Capacity"), add=["[[Strength Ranks and Speed Ranks|Strength ranks]] raise a character's effective Strength for carrying."]),
]

XP_AWARDS = with_body(c1("Experience Awards"), add=["Naruto d20 missions and exams refer to the awards table (Table 7-8 of the d20 Modern Core Rulebook); see [[Quests and Events]]."])

# ------------------------------------------------------------------ Skills
SKILL_BASICS = {"t": "How Skills Work", "pg": 43, "b": [
   "Skills are things a character has trained in, such as climbing, hiding or medicine. A **skill check** is 1d20 + ranks in the skill + the modifier of the skill's key ability (shown in brackets after its name, such as Dex) + other modifiers, against a DC or an opposed check.",
   "Characters gain **skill points** each level (four times as many at 1st level) and spend them on **ranks**. Ranks in a **class skill** (one listed by the character's class) cost 1 point each, up to the character's level + 3. Other skills are **cross-class**: each rank costs 2 points, up to half that maximum. Skills marked **trained only** can't be used at all without at least 1 rank.",
   "Armor and heavy loads give a penalty to Balance, Climb, Escape Artist, Hide, Jump, Move Silently and Tumble (double for Swim). Many skills give a +2 **synergy** bonus to a related skill once a character has 5 ranks.",
   "Naruto d20 uses every skill from d20 Modern, adds new uses for many of them (listed under each skill below), and adds new skills: [[Chakra Control (Wis)|Chakra Control]], [[Fuinjutsu (Int)|Fuinjutsu]], [[Genjutsu (Cha)|Genjutsu]], [[Ninjutsu (Int)|Ninjutsu]], [[Taijutsu (Str)|Taijutsu]] and [[Sign Language (None)|Sign Language]]."]}
SKILL_OVERRIDE = {
 "Jump": "Leap across gaps (a long jump) or up onto things (a high jump), and reduce damage when jumping down. A long jump's DC is the distance in feet + 5 (a 10-foot gap is DC 15). The check is modified by speed: +4 for every 10 feet above 30 feet, −6 for every 10 feet below. A character can't jump farther than their speed, and an untrained character who fails by 5 or more lands prone. Naruto d20 makes jumping easier; the details follow.",
 "Tumble": "Roll, dive and flip: land softly from a fall, and move past or through opponents without giving them free attacks (see attacks of opportunity under [[Combat]]). A character who fails a check to tumble past an opponent still moves, but provokes attacks as normal. Armor and heavy loads make tumbling harder. The DCs are below.",
 "Concentration": "Keep your focus when something might break it: taking damage, harsh weather, or using a skill that would let an adjacent enemy attack you. The DC depends on the distraction; on a failure, the action fails. Many chakra-related checks use [[Chakra Control (Wis)|Chakra Control]] instead.",
 "Knowledge": "Know facts in a field. Knowledge is split into separate skills, each bought on its own: arcane lore, art, behavioral sciences, business, civics, current events, earth and life sciences, history, physical sciences, popular culture, streetwise, tactics, technology, and theology and philosophy; Naruto d20 adds ninja lore (below). Easy questions are DC 10, basic ones DC 15, tough ones DC 20 to 30. Knowledge can also estimate an object's purchase DC.",
}

# ------------------------------------------------------------------ Feats
FEAT_SECTION = ("Standard Feats", "These feats come from the d20 Modern core rules and are available to every Naruto d20 character, "
                "alongside the feats above. Many class tables and prerequisites refer to them. Feats about firearms and "
                "vehicles rarely come up in a shinobi game.")
