Write a scripted trigger `can_offer_pact` in `common/scripted_triggers/pacts.hsl`. It runs on the country that offers a pact. All of
this must hold:

- it is led by the computer;
- its stability is at least 40 % and its war support is not above 80 %;
- the world tension is below 50 % (variable `global.threat`, from 0 to 1);
- the date is after 1 March 1937;
- it is not Germany, on either side of a German civil war;
- there is another country, not its subject and not its overlord, that has an opinion of us above 30, whose capital is on the continent
  `europe`, and that has at least 20 divisions;
- the declared variable `last_offer_month` (kind number) of our country is at least 6 months behind the global variable `months_elapsed` (declared,
  kind number).

Names of the game: `is_ai`, `has_stability`, `has_war_support`, `date`, `any_other_country`, `is_subject_of(<country>)`,
`has_opinion: target(<country>) value > <number>`, `capital_scope`, `is_on_continent(<continent>)`, `num_divisions`.
