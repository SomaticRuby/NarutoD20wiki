"""'In plain terms' boxes: a newcomer's summary at the top of the densest pages. Written in our own words from the
book's rules (every number checked against the page it summarizes). A line starting with "- " is a list item.
[[Target]] / [[Target|label]] are links, **x** is bold."""

PLAIN = {
 ("Basic Game Mechanics", 1): [
  "Naruto d20 is built on the d20 Modern roleplaying game. This chapter holds the rules everyone uses at the table: how rolls work, combat, injury, and chakra. "
  "Most of it is d20 Modern's rules with Naruto d20's changes already applied; the official d20 Modern wording sits in the boxes marked **Official d20 Modern rules text**.",
  "A good reading order for a new player:",
  "- [[How to Play]]: dice, ability scores, checks and saves.",
  "- [[Chakra]]: the energy that powers techniques, and Naruto d20's biggest addition.",
  "- [[Combat]], then [[Combat Maneuvers and Modifiers]] and [[Injury, Death and Healing]] when a fight comes up.",
  "- [[Character Creation]]: a step-by-step checklist for making a character.",
  "This page itself adds two things. Four new kinds of energy damage (earth, water, wind and holy), and the **Learn check**: "
  "roll 1d20 + your character level + the relevant ability modifier. Learn checks are mostly used to learn new techniques. You can take 10 on them, but never take 20.",
 ],
 ("Character Creation", 1): [
  "Making a character is a checklist. Work through it in order, and show the result to your Game Master (GM) before you play:",
  "- **Ability scores:** buy them with points. Every score starts at 8; player characters usually get 32 or 36 points.",
  "- **Race and basic class:** most characters are human. Your first class decides your hit points, skills and early abilities.",
  "- **Hit points:** at 1st level, the highest roll of your class's Hit Die, plus your Constitution modifier.",
  "- **Chakra:** your pool is 4 at 1st level, plus your Constitution modifier if it is above 0. Your reserve is 2.",
  "- **Occupation, action points, skills and feats:** at 1st level every basic class gives 5 action points.",
  "- **Wealth and equipment:** wealth starts at 2d4 plus any bonus from your occupation. Spend it on gear.",
  "- **Techniques:** start with 1d4+1. If you have ranks in Ninjutsu, you usually also get the three basic Ninjutsu (Bunshin no Jutsu, Henge no Jutsu and Kawarimi no Jutsu) for free.",
  "**Example:** a 1st-level character with Constitution 14 (+2 modifier) has a chakra pool of 4 + 2 = 6, a chakra reserve of 2, and 5 action points.",
 ],
 ("Chakra", 1): [
  "Chakra is the energy that powers techniques. Every character tracks two numbers:",
  "- **Chakra pool:** the energy you actually spend. Each technique lists a chakra cost, paid from the pool. "
  "You get 2 per level (doubled at 1st level), plus your Constitution modifier times your level if the modifier is above 0.",
  "- **Chakra reserve:** a backup tank of 2 per level. With ranks in [[Chakra Control]] you can draw on it to refill your pool; without any ranks, you can't use it at all.",
  "**Example:** a 5th-level character with Constitution 14 (+2) has a pool of 4 + 2 + 2 + 2 + 2 = 12, plus 2 × 5 = 10 bonus chakra, for 22. Their reserve is 10.",
  "**Running low has a price.** A night's rest (about 8 hours) refills the whole pool, but the reserve only comes back by your character level each night. "
  "Below half your reserve you are fatigued (after the fight, if it dropped during one), and below a quarter you are fatigued at once. "
  "If your pool hits 0, your whole reserve is used up to put 1 chakra back, and you suffer **chakra depletion**: exhausted, and slow to recover.",
  "The rest of this page covers your **elemental nature** (the element whose Ninjutsu you can learn, chosen at 1st level, with more at higher levels) "
  "and **chakra resistance**, a defense some creatures have against techniques.",
 ],
 ("Techniques", 10): [
  "A technique (jutsu) is a ninja ability, from walking up walls to breathing fire. Each one belongs to a type, and each type has its own skill and ability score:",
  "- **Chakra Control** (Wisdom), **Fuinjutsu**, sealing (Intelligence), **Genjutsu**, illusions (Charisma), **Ninjutsu** (Intelligence) and **Taijutsu**, physical combat (Strength).",
  "**Learning one:** your level must be at least the technique's rank (1 to 14; rank 15 and up is epic), with at least that many ranks in its skill. "
  "You then make Learn checks against its Learn DC and need 1 to 4 successes, depending on how complex it is. Each attempt takes a number of days equal to the rank. "
  "New characters skip this and simply start with their techniques; see [[Character Creation]].",
  "**Using one:** pay its chakra cost from your pool. If your skill ranks reach the technique's threshold, it simply works. If not, roll a skill check against its Perform DC "
  "(10 + rank + an adjustment for complexity); failing wastes your action but not your chakra. A target who gets a saving throw rolls against 10 + the rank + your ability modifier.",
  "Start with [[How Techniques Work]] to read a technique's entry, then browse a category from the sidebar, or line techniques up side by side in the [[#compare|compare table]].",
 ],
}
