Write a scripted trigger `is_open_target` in `common/scripted_triggers/targets.hsl` and use it in the decision below.

The trigger runs on a country that may be attacked. It asks about the country that wants to attack. It holds when all of this is
true:

- the attacker has the candidate in its array `rivals[]` (declared, kind country);
- the candidate has no war with the attacker;
- the candidate is neither in a faction with the attacker nor its subject;
- the candidate owns a state that is a core of the attacker.

The decision `press_claims` in `common/decisions/claims.hsl`, category `foreign_politics`, belongs to the attacker. `available` holds when any other
country is an open target. `complete_effect` gives every open target 5 % less stability and the attacker 10 political power for
each of them.

Names of the game: `any_other_country`, `every_other_country`, `is_in_faction_with(<country>)`, `is_subject_of(<country>)`,
`has_war_with(<country>)`, `any_owned_state`, `is_core_of(<country>)`, `add_stability(<number>)`, `add_political_power(<number>)`.
