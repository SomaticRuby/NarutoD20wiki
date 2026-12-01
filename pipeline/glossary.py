"""Glossary of game terms for newcomers -> /home/claude/site/glossary.json.

Each entry: term, also (other spellings shown in text), group, def (plain language, checked against the
book and the d20 Modern rules as presented on this wiki), see (anchor of the full rule), mark (1 = underline
the first unlinked mention on a page so it gets a hover definition).
"""
import json, re

G = []
def g(group, term, d, see, also=(), mark=0):
    G.append({"term": term, "also": list(also), "group": group, "def": d, "see": see, "mark": mark})

# ---------------------------------------------------------------- dice and the basic roll
B = "Dice and the basic roll"
g(B, "d20", "A twenty-sided die. Most rolls in the game are 1d20 plus modifiers, compared to a target number. 2d6 means two six-sided dice added together; d% means a number from 1 to 100.",
  "how-to-play--what-playing-looks-like", ("1d20", "d%"))
g(B, "Modifier", "A number added to (bonus) or subtracted from (penalty) a roll. Most come from ability scores, skill ranks, feats and circumstances.",
  "how-to-play--the-basic-roll", ("bonus", "penalty"))
g(B, "Difficulty Class (DC)", "The number a roll must meet or beat to succeed. DC 10 is easy, 15 moderate, 20 hard, 25 or more very hard.",
  "how-to-play--the-basic-roll", ("DC",), mark=1)
g(B, "Check", "A d20 roll to see whether an action succeeds: a skill check, ability check, level check or Learn check. Roll 1d20, add modifiers, compare to the DC.",
  "how-to-play--checks-saves-and-opposed-rolls", ("skill check", "ability check"))
g(B, "Opposed check", "Two characters roll and the higher total wins, for example one character's Hide check against another's Spot check.",
  "how-to-play--checks-saves-and-opposed-rolls", ("opposed roll",), mark=1)
g(B, "Level check", "1d20 + character level. Used, for example, to get a technique past a creature's chakra resistance.",
  "how-techniques-work--chakra-resistance", (), mark=1)
g(B, "Natural 20 / natural 1", "The die itself shows 20 or 1, before modifiers. On an attack roll a natural 20 always hits and a natural 1 always misses.",
  "combat--combat-statistics", ("natural 20", "natural 1"), mark=1)
g(B, "Taking 10", "Skipping the roll and counting it as a 10, allowed when the character isn't threatened or distracted. Allowed on Learn checks.",
  "how-to-play--taking-10-taking-20-and-aid-another", ("take 10",), mark=1)
g(B, "Taking 20", "Counting the roll as a 20 by retrying until it works; needs plenty of time and no penalty for failure, and takes about 20 times as long. Not allowed on Learn checks.",
  "how-to-play--taking-10-taking-20-and-aid-another", ("take 20",), mark=1)
g(B, "Aid another", "A helper rolls the same check against DC 10; if they succeed, the main character gets +2. In Naruto d20 nobody can aid another to perform or identify a technique, with rare exceptions such as summoning.",
  "how-to-play--taking-10-taking-20-and-aid-another", (), mark=1)
g(B, "Stacking", "Whether two bonuses add together. Bonuses of different types (dodge, competence, morale and so on) add up; two bonuses of the same named type usually don't, and only the higher one counts.",
  "combat--other-combat-rules", ("stack", "bonus type"), mark=0)
g(B, "Game Master (GM)", "The player who describes the world, plays every other character and decides how the rules apply.",
  "how-to-play--what-playing-looks-like", ("GM",), mark=1)
g(B, "Nonplayer character (NPC)", "Any character run by the GM rather than by a player.",
  "how-to-play--what-playing-looks-like", ("NPC",), mark=1)

# ---------------------------------------------------------------- characters
C = "Characters"
g(C, "Ability scores", "Six numbers describing a character's raw talent: Strength (Str), Dexterity (Dex), Constitution (Con), Intelligence (Int), Wisdom (Wis) and Charisma (Cha). 10–11 is average.",
  "how-to-play--ability-scores", ("ability score",), mark=1)
g(C, "Ability modifier", "The bonus or penalty an ability score gives to rolls: (score − 10) ÷ 2, rounded down. 10–11 gives +0, 14–15 gives +2, 18–19 gives +4, 8–9 gives −1.",
  "how-to-play--ability-scores", (), mark=1)
g(C, "Point buy", "The usual way to make ability scores in Naruto d20: every score starts at 8 and you spend points to raise them. Heroes typically get 32 or 36 points.",
  "character-creation--ability-scores", ("point-buy",), mark=1)
g(C, "Level", "A character's overall power, from 1st to 20th (higher with the Epics rules). Each level is taken in a class. Character level is the total of all class levels.",
  "how-to-play--levels-and-experience", ("character level",), mark=1)
g(C, "Experience points (XP)", "Points earned by overcoming challenges; enough XP gives a new level. Some techniques also cost XP to use.",
  "how-to-play--levels-and-experience", ("XP",), mark=1)
g(C, "Class", "A character's training and role. Each class has a level-by-level table of attack, save, Defense and Reputation bonuses and special abilities.",
  "how-to-play--classes", (), mark=0)
g(C, "Basic class", "The six classes everyone starts in: Strong, Fast, Tough, Smart, Dedicated and Charismatic Hero, each ten levels long.",
  "chapter-basic-classes", ("basic classes",), mark=1)
g(C, "Advanced and prestige classes", "Specialized classes, such as Elementalist or Medical Specialist, open to characters who meet their requirements.",
  "chapter-advanced-and-prestige-classes", ("advanced class", "prestige class"), mark=1)
g(C, "Multiclassing", "Taking levels in more than one class. Attack and save bonuses from all classes add together.",
  "how-to-play--multiclassing", ("multiclass",), mark=1)
g(C, "Starting occupation", "A background chosen at 1st level, such as Academy Student or Wandering Ninja, that gives extra class skills, a feat or wealth.",
  "chapter-starting-occupations", ("occupation",), mark=1)
g(C, "Talent", "A special ability picked from a basic class's talent trees as the character gains levels in that class.",
  "how-to-play--classes", ("talent tree",), mark=1)
g(C, "Feat", "A special ability or knack, such as Power Attack or Improved Chakra Pool. Characters gain one at 1st level and another every three levels, plus bonus feats from classes.",
  "chapter-feats", ("feats",))
g(C, "Skill", "A trained ability such as Hide, Spot or Ninjutsu. A skill check is 1d20 + skill ranks + the skill's ability modifier.",
  "chapter-skills--how-skills-work", ("skills",))
g(C, "Ranks", "Points invested in a skill. Each rank adds +1 to checks with that skill; the maximum is character level + 3. Techniques often require a number of ranks.",
  "chapter-skills--how-skills-work", ("skill ranks",), mark=0)
g(C, "Class skill", "A skill listed for a class. Skill points spent on class skills buy one rank each; other skills cost two points per rank.",
  "chapter-skills--how-skills-work", ("class skills", "cross-class"), mark=1)
g(C, "Synergy bonus", "A bonus to one check from having ranks in a related skill (usually +2 for 5 or more ranks), or from repeated attempts at learning a technique.",
  "chapter-skills--how-skills-work", ("synergy",), mark=1)
g(C, "Hit points (hp)", "How much damage a character can take. At 0 a character is disabled, from −1 to −9 dying, and at −10 dead.",
  "injury-death-and-healing--hit-points-and-effects-of-damage", ("hit points", "hp"), mark=1)
g(C, "Hit Die", "The die a class rolls for hit points each level (for example d8). At 1st level a character gets the maximum.",
  "how-to-play--multiclassing", ("hit dice", "HD"), mark=1)
g(C, "Action points", "A pool of points a hero spends to add 1d6 to a roll, power some abilities, or (in Naruto d20) gain 1d6 temporary chakra or boost a Learn check.",
  "how-to-play--action-points", ("action point",), mark=1)
g(C, "Reputation", "How well known a character is, for good or ill. A Reputation check can earn a bonus or penalty with people who recognise the hero.",
  "how-to-play--reputation", ("Reputation bonus",), mark=1)
g(C, "Wealth bonus", "d20 Modern's abstract measure of money. Buying an item means comparing its purchase DC to the wealth bonus; expensive purchases lower it.",
  "chapter-equipment--wealth-and-buying-equipment", ("Wealth", "purchase DC"), mark=1)
g(C, "Heroic and ordinary characters", "Player characters and important NPCs are heroic and get action points and full chakra. Ordinary characters (most civilians) get fewer benefits, such as a single point of chakra reserve.",
  "chakra--chakra-pool", ("heroic", "ordinary", "nonheroic"), mark=0)
g(C, "Bloodline", "An inherited power passed down a family line, such as the Sharingan or Byakugan, gained with the bloodline feats and advanced through bloodline levels.",
  "chapter-bloodlines-and-templates--bloodlines", ("bloodlines", "kekkei genkai"), mark=0)
g(C, "Doujutsu", "Eye techniques: bloodlines such as the Sharingan and Byakugan, and the Genjutsu subtype that works through the user's gaze.",
  "technique-types-and-subtypes", (), mark=1)
g(C, "Template", "A package of changes added to a creature or character, such as being a jinchuuriki or bearing a cursed seal.",
  "chapter-bloodlines-and-templates", ("templates",), mark=0)
g(C, "Epic", "Rules for play past 20th level, along with epic feats and epic techniques (rank 15 and higher).",
  "chapter-epics", ("epic level",), mark=0)
g(C, "Level adjustment", "A number added to a powerful race's or template's level to work out how strong the character really is. It doesn't count toward which technique ranks the character can learn.",
  "how-techniques-work--rank-complexity-rating", ("LA",), mark=1)

# ---------------------------------------------------------------- combat
K = "Combat"
g(K, "Round", "One 6-second slice of combat, in which everyone gets one turn.",
  "combat--the-combat-round", ("rounds",), mark=0)
g(K, "Initiative", "The order in which combatants act, decided at the start of a fight by 1d20 + Dexterity modifier.",
  "combat--initiative-and-surprise", ("initiative check",), mark=1)
g(K, "Surprise round", "A first round in which only combatants who noticed the enemy can act, taking one attack or move action each.",
  "combat--initiative-and-surprise", (), mark=1)
g(K, "Attack roll", "1d20 + base attack bonus + Strength (melee) or Dexterity (ranged) modifier + size modifier. It hits if it equals or beats the target's Defense.",
  "combat--combat-statistics", ("attack rolls",), mark=1)
g(K, "Base attack bonus", "The attack bonus a character's classes give. At +6 or more it grants extra attacks in a full attack.",
  "how-to-play--classes", ("BAB",), mark=1)
g(K, "Defense", "How hard a character is to hit (other d20 games call it Armor Class): 10 + Dexterity modifier + class Defense bonus + armor + size + other modifiers.",
  "combat--combat-statistics", ("Defense score",), mark=0)
g(K, "Touch attack", "An attack that only has to make contact, so it ignores armor and natural armor. Many techniques use ranged touch attacks.",
  "combat--combat-statistics", ("touch attacks", "ranged touch attack", "melee touch attack"), mark=1)
g(K, "Saving throw", "A roll to resist something harmful: Fortitude (toughness, Con), Reflex (dodging, Dex) or Will (mental resistance, Wis). 1d20 + base save + ability modifier against the effect's DC.",
  "how-to-play--checks-saves-and-opposed-rolls", ("save", "saves", "Fortitude save", "Reflex save", "Will save"), mark=1)
g(K, "Attack action", "The main action on a turn: making one attack, or using most skills, feats and many techniques. Some books call it a standard action.",
  "combat--the-combat-round", ("attack actions", "standard action"), mark=1)
g(K, "Move action", "A turn's movement: moving up to your speed, drawing a weapon, standing up and similar. You can take two instead of a move and an attack.",
  "combat--the-combat-round", ("move-equivalent action", "move actions"), mark=1)
g(K, "Full-round action", "An action that uses a whole turn, such as a full attack, a charge or running.",
  "combat--the-combat-round", ("full-round actions",), mark=1)
g(K, "Full attack", "A full-round action making every attack a character's base attack bonus (and high Speed rank) allows.",
  "combat--the-combat-round", ("full-attack action",), mark=1)
g(K, "Free action", "Something so quick it takes no real time, such as speaking a few words or dropping an item.",
  "combat--the-combat-round", ("free actions",), mark=1)
g(K, "Swift action", "A Naruto d20 action type: one per round, taken on your own turn, often used to perform quick techniques or tap chakra reserves.",
  "combat--actions", ("swift actions",), mark=1)
g(K, "Instant action", "A Naruto d20 action type: one per round, usable even on someone else's turn, for counters and escapes such as Kawarimi no Jutsu.",
  "combat--actions", ("instant actions",), mark=1)
g(K, "Quickened action", "In Naruto d20, an extra move, attack or full-round action gained from a feat or class ability, such as Heroic Surge.",
  "combat--actions", ("quickened actions",), mark=1)
g(K, "5-foot step", "Moving one square without provoking attacks of opportunity; allowed once per round if you don't otherwise move.",
  "combat--the-combat-round", ("five-foot step",), mark=1)
g(K, "Readied action", "Preparing an action with a trigger (\"if he moves, I throw a kunai\"), which then happens right before the trigger.",
  "combat--delay-and-ready", ("ready an action", "ready"), mark=0)
g(K, "Threatened square", "A square you could attack in melee, usually the ones next to you.",
  "combat--attacks-of-opportunity", ("threatens", "threatened"), mark=1)
g(K, "Attack of opportunity", "A free melee attack against an enemy who drops their guard in a square you threaten, for example by moving away or performing a technique.",
  "combat--attacks-of-opportunity", ("attacks of opportunity", "AoO"), mark=1)
g(K, "Flat-footed", "Not yet ready in a fight (hasn't acted yet, or caught off guard). A flat-footed character loses its Dexterity bonus to Defense.",
  "conditions--flat-footed", (), mark=0)
g(K, "Flanking", "Attacking an enemy that an ally threatens from the opposite side gives +2 on melee attacks.",
  "combat-maneuvers-and-modifiers--flanking-and-other-modifiers", ("flank", "flanks"), mark=1)
g(K, "Cover", "Something between you and an attacker that blocks attacks, giving a bonus to Defense and Reflex saves.",
  "combat-maneuvers-and-modifiers--cover", (), mark=0)
g(K, "Concealment", "Anything that hides a target from view (darkness, fog, smoke), giving attacks a chance to miss outright.",
  "combat-maneuvers-and-modifiers--concealment", ("miss chance",), mark=1)
g(K, "Critical hit", "A hit that deals extra damage. A roll in the weapon's threat range threatens a critical; a second attack roll confirms it.",
  "combat-maneuvers-and-modifiers--critical-hits", ("critical", "crit", "threat range"), mark=1)
g(K, "Grapple", "Wrestling with an opponent: grabbing, holding and pinning. Grappled and pinned characters can't use hand seals.",
  "combat-maneuvers-and-modifiers--grapple", ("grappling", "grapple check"), mark=0)
g(K, "Reach", "How far away a creature can attack in melee; normally the adjacent squares (5 feet).",
  "combat--movement-size-and-reach", (), mark=0)
g(K, "Speed", "How far a character moves with one move action, in feet; humans normally 30 feet. Speed ranks raise it.",
  "combat--movement-size-and-reach", ("land speed",), mark=0)
g(K, "Nonlethal damage", "Damage that knocks out rather than kills, from unarmed attacks and some weapons.",
  "injury-death-and-healing--nonlethal-damage", (), mark=1)
g(K, "Massive damage", "In Naruto d20, an effect that forces a Fortitude save (DC 15) to avoid dropping to −1 hit points and dying.",
  "injury-death-and-healing--massive-damage", (), mark=1)
g(K, "Energy damage", "Damage from fire, cold, electricity, acid and sonic, plus Naruto d20's earth, water, wind and holy. Energy resistance reduces it.",
  "chapter-basic-game-mechanics--energy-damage", ("energy resistance",), mark=1)
g(K, "Damage reduction (DR)", "Ignores a set amount of damage from each physical hit. \"DR 5/dark iron\" means 5 points are ignored unless the weapon is dark iron.",
  "injury-death-and-healing--hit-points-and-effects-of-damage", ("damage reduction", "DR"), mark=1)
g(K, "Hardness", "Damage reduction for objects: subtract it from every hit an object takes.",
  "combat-maneuvers-and-modifiers--attacking-objects", (), mark=1)
g(K, "Condition", "A lasting state such as stunned, prone or fatigued, with set effects. Each one is defined on the Conditions page.",
  "conditions", ("conditions",), mark=0)
g(K, "Short rest", "A 5-minute break that restores encounter-based abilities and, twice a day, a little chakra.",
  "combat--other-combat-rules", ("resting period", "short resting period"), mark=1)
g(K, "Encounter", "A single fight or challenge. Abilities usable \"per encounter\" come back after a short rest.",
  "combat--other-combat-rules", ("per encounter",), mark=0)
g(K, "Extraordinary (Ex) and supernatural (Su) abilities", "Labels on special abilities. Extraordinary (Ex) abilities come from training or physical nature, such as Speed ranks; supernatural (Su) abilities are mystical in nature.",
  "strength-ranks-and-speed-ranks", ("(Ex)", "(Su)"), mark=0)

# ---------------------------------------------------------------- chakra and techniques
T = "Chakra and techniques"
g(T, "Chakra", "A being's life energy. Characters spend it from their chakra pool to perform techniques and power some abilities.",
  "chakra", (), mark=0)
g(T, "Chakra pool", "The chakra a character can spend before running out: 2 per level (doubled at 1st), plus Constitution modifier × level. It refills after a night's rest.",
  "chakra--chakra-pool", (), mark=1)
g(T, "Chakra reserve", "Back-up chakra (2 per level) that can refill the pool with a Chakra Control check. Below 50% the character is fatigued; at 0 they suffer chakra depletion.",
  "chakra--chakra-pool", ("chakra reserves", "reserve", "reserves"), mark=1)
g(T, "Chakra depletion", "The state of having no chakra reserve left. The character is exhausted until the reserve is back to half, then fatigued until it fully recovers.",
  "chakra--chakra-depletion", (), mark=1)
g(T, "Chakra damage", "Damage dealt directly to a character's chakra pool rather than hit points.",
  "chakra--chakra-damage", (), mark=1)
g(T, "Chakra signature", "The unique feel of a creature's chakra, which characters who can sense chakra recognise like a face or a scent.",
  "chakra--chakra-pool", (), mark=1)
g(T, "Chakra resistance", "A defence against chakra-based attacks. To affect a resistant creature, the user must beat its chakra resistance with a level check.",
  "how-techniques-work--chakra-resistance", (), mark=1)
g(T, "Elemental chakra nature", "The element a character's chakra leans toward: earth, fire, lightning, water or wind. The first one gained, at 1st level, is the character's affinity.",
  "chakra--elemental-chakra-nature", ("chakra nature", "nature transformation"), mark=1)
g(T, "Affinity", "A character's first elemental nature. It lets them learn elemental Ninjutsu of that element: Katon needs Fire, Suiton Water, Fuuton Wind, Raiton Lightning, Doton Earth.",
  "chakra--elemental-chakra-nature", ("elemental affinity",), mark=1)
g(T, "Technique", "A ninja art: Chakra Control, Fuinjutsu, Genjutsu, Ninjutsu or Taijutsu. Characters learn techniques with Learn checks and perform them by meeting perform requirements and paying chakra.",
  "how-techniques-work", ("jutsu",), mark=0)
g(T, "Technique type", "The family a technique belongs to (Chakra Control, Fuinjutsu, Genjutsu, Ninjutsu, Taijutsu, plus Training and Hachimon Tonkou), each tied to its own skill and ability score.",
  "technique-types-and-subtypes", (), mark=0)
g(T, "Subtype", "A narrower group within a technique type, such as Katon (fire Ninjutsu) or Strike (Taijutsu). Some subtypes need an affinity or feat to learn.",
  "technique-types-and-subtypes", ("subtypes",), mark=0)
g(T, "Descriptor", "A tag in square brackets after a technique's type, such as [fire] or [mind-affecting], that governs how it interacts with other rules.",
  "how-techniques-work--descriptor", ("descriptors",), mark=0)
g(T, "Technique rank", "How difficult a technique is, from 1 to 14 (15 and up is Epic). You must be at least that level and have that many ranks in the technique's skill to learn it.",
  "how-techniques-work--rank-complexity-rating", ("rank",), mark=0)
g(T, "Complexity rating", "A technique's class from E-Class to Epic (E, D, C, B, A, S, Super S, Epic), adding to its Learn DC and Perform DC.",
  "how-techniques-work--rank-complexity-rating", ("E-Class", "D-Class", "C-Class", "B-Class", "A-Class", "S-Class"), mark=1)
g(T, "Learn check", "1d20 + character level + the technique's ability modifier, used to learn, create, develop and master techniques. You can take 10 but not 20.",
  "chapter-basic-game-mechanics--learn", ("Learn checks",), mark=1)
g(T, "Learn DC", "The target for Learn checks: 10 + the technique's rank + its complexity rating. A technique also lists how many successes are needed.",
  "learning-and-performing-techniques", (), mark=1)
g(T, "Successes", "How many times the Learn DC must be beaten to learn a technique. Each attempt takes one day per technique rank.",
  "learning-and-performing-techniques", ("success",), mark=0)
g(T, "Perform requirements", "What it takes to use a known technique: either a set number of ranks in its skill (the threshold) or a successful skill check against its Perform DC.",
  "learning-and-performing-techniques--perform-requirements", ("perform requirement",), mark=1)
g(T, "Perform check", "The check to use a technique, rolled with the skill that matches its type: Ninjutsu, Genjutsu, Taijutsu, Chakra Control or Fuinjutsu (1d20 + ranks + ability modifier + bonuses). It is not the Perform (Cha) skill used to entertain an audience.",
  "learning-and-performing-techniques--perform-requirements", ("Perform checks",), mark=1)
g(T, "Skill threshold", "The number of skill ranks at which a character performs a technique automatically, with no check.",
  "learning-and-performing-techniques--perform-requirements", ("threshold",), mark=1)
g(T, "Perform DC", "The skill check needed to perform a technique when below its skill threshold: 10 + rank + complexity rating. Failing wastes the action but not the chakra.",
  "learning-and-performing-techniques--perform-requirements", (), mark=1)
g(T, "Mastery", "Further training in a known technique, in five steps, each giving bonuses such as easier performing and a higher effective level.",
  "learning-and-performing-techniques", ("masteries", "mastering"), mark=1)
g(T, "Components", "What a technique needs: hand seals (H), half seals (S), concentration (C), mobility (M), a focus (F), expendable items (X), physical health (P) or XP.",
  "how-techniques-work--components", ("component",), mark=1)
g(T, "Hand seals", "Finger positions that mould chakra for a technique. They need two free hands, so they can't be made while grappled or pinned.",
  "how-techniques-work--components", ("hand seal", "half seals", "half-seals"), mark=1)
g(T, "Empower", "Spending extra chakra on a technique that has the Empower (E) component to make it stronger or last longer.",
  "how-techniques-work--components", ("empowered", "empowering"), mark=1)
g(T, "Close, medium and long range", "Standard technique ranges that grow with the user's level: close is 10 ft. + 5 ft. per two levels, medium 20 + 10 ft. per two levels, long 30 + 15 ft. per two levels.",
  "how-techniques-work--range", ("close range", "medium range", "long range"), mark=1)
g(T, "Burst, cone and spread", "Area shapes. A burst fills a radius around a point, a cone fans out from the user, and a spread flows around corners.",
  "how-techniques-work--area", ("burst", "cone", "spread", "emanation"), mark=0)
g(T, "Line of effect", "A clear straight path from the user to a target or point. Solid barriers block it; fog and darkness don't.",
  "how-techniques-work--area", (), mark=1)
g(T, "Stance", "A technique that holds a fighting posture for the encounter, until dismissed or switched. Only one stance can be active at a time.",
  "how-techniques-work--duration", ("stances",), mark=0)
g(T, "Dismissible (D)", "A duration marked (D) can be ended early by the user as an attack action.",
  "how-techniques-work--duration", ("dismissible",), mark=1)
g(T, "Technique save DC", "The DC to resist a technique: 10 + technique rank + the user's relevant ability modifier (an optional rule uses half the rank).",
  "how-techniques-work--saving-throw", (), mark=0)
g(T, "Negates, half, partial", "How a technique's saving throw works. Negates means no effect on a success; half halves the damage; partial means a lesser effect still happens.",
  "how-techniques-work--saving-throw", ("negates", "Fortitude negates", "Reflex negates", "Reflex half", "Fortitude half", "Will negates", "Will partial", "Fortitude partial", "Reflex partial", "Will half"), mark=1)
g(T, "Mind-affecting", "A descriptor for effects that work on the mind. They only affect creatures with an Intelligence score of 1 or higher.",
  "how-techniques-work--descriptor", (), mark=1)
g(T, "Hijutsu", "A secret technique, usually belonging to a clan. Anyone outside its clan or village takes −2 on Learn checks for it.",
  "technique-types-and-subtypes", ("hijutsus",), mark=1)
g(T, "Kinjutsu", "A forbidden technique, sealed away or lost. It can't be developed by observation, only learned from a scroll or a teacher.",
  "technique-types-and-subtypes", (), mark=1)
g(T, "Training technique", "A technique that permanently improves the character rather than being performed. Training techniques have no chakra cost unless stated.",
  "technique-types-and-subtypes", ("training techniques",), mark=1)
g(T, "Hachimon Tonkou", "The Eight Gates: techniques that unlock the body's limits at a heavy cost. Only characters with the Hachimon Tonkou feat can learn them.",
  "technique-types-and-subtypes", ("Eight Gates",), mark=1)
g(T, "Meta-Chakra feat", "A feat that changes how a technique works (larger, longer, cheaper and so on), usually by raising its complexity.",
  "chapter-feats", ("Meta-Chakra",), mark=1)
g(T, "Strength ranks and Speed ranks", "Naruto d20's superhuman strength and speed, from 0 to 10. Each rank gives bonuses and costs chakra over time while active.",
  "strength-ranks-and-speed-ranks", ("Strength rank", "Speed rank", "Speed ranks", "Strength ranks"), mark=1)
g(T, "Kawarimi defense", "A property of very fast attacks: the target can't use defensive maneuvers or 'avoid an attack' against it unless moving at a high enough Speed rank.",
  "strength-ranks-and-speed-ranks", (), mark=1)
g(T, "Avoiding an attack", "Using a technique (such as Kawarimi no Jutsu) to escape or soften an attack. Limited to 5 uses per day.",
  "how-techniques-work--descriptive-text", ("avoid an attack",), mark=1)
g(T, "Summoning", "Calling animals or creatures through a contract with their kind, usually sealed in blood.",
  "chapter-summoning", ("summon",), mark=0)

# ---------------------------------------------------------------- ninja world
W = "The ninja world"
g(W, "Shinobi", "A ninja, trained in combat, stealth and chakra techniques and usually serving a hidden village.",
  "chapter-ninja-ranks", ("ninja", "kunoichi"), mark=0)
g(W, "Genin, chuunin and jounin", "The main ninja ranks: genin (junior ninja on low-risk missions), chuunin (squad leaders) and jounin (elite ninja and team instructors).",
  "chapter-ninja-ranks", ("genin", "chuunin", "jounin"), mark=0)
g(W, "Kage", "The leader of a hidden village and usually its strongest ninja.",
  "chapter-ninja-ranks", (), mark=0)
g(W, "ANBU", "A village's black-ops unit of assassins, spies and saboteurs, answering directly to the Kage.",
  "chapter-ninja-ranks", (), mark=0)
g(W, "Rogue ninja", "A ninja who has abandoned their village; also called a missing-nin. Hunted by hunter ninja and usually with a bounty.",
  "chapter-ninja-ranks", ("missing-nin",), mark=1)
g(W, "Mission ranks", "Missions are graded D (easiest) through C, B, A and S, which sets their danger and their price.",
  "chapter-quests-and-events", ("D-Rank", "C-Rank", "B-Rank", "A-Rank", "S-Rank"), mark=0)
g(W, "Romaji", "Japanese written in the Latin alphabet. Technique names are in romaji, followed by an English translation in brackets.",
  "how-techniques-work--name", (), mark=0)

# ---------------------------------------------------------------- export
pages = json.load(open("/home/claude/site/pages.json"))
anchors = {x["id"] for x in pages} | {b["id"] for x in pages for b in x["b"] if b.get("id")}
alias = json.load(open("/home/claude/site/aliases.json"))
bad = []
for e in G:
    s = e["see"]
    if s not in anchors:
        if s in alias and alias[s] in anchors:
            e["see"] = alias[s]
        else:
            bad.append((e["term"], s))
assert not bad, bad
seen = set()
for e in G:
    k = e["term"].lower()
    assert k not in seen, k
    seen.add(k)
G.sort(key=lambda e: re.sub(r"[^a-z0-9]", "", e["term"].lower()))
json.dump(G, open("/home/claude/site/glossary.json", "w"), ensure_ascii=False)
print("glossary terms:", len(G), "| marked:", sum(e["mark"] for e in G))
