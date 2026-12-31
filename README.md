# The next 1,000 years

[![The Earth in one of the futures](docs/preview.png)](https://prakhar0517.github.io/next-1000-years/futures.html)

**Three human peoples and one AI share the Earth, from 2026 to 3026. They start as partners. Then food runs short.**

Every people, and the AI, is played by a separate [Claude](https://claude.com). The first game hasn't been played yet. [10,000 futures with dice](https://prakhar0517.github.io/next-1000-years/futures.html) are ready to watch.

## How it works

1. **Four players share one Earth:** three human peoples, North, Coast and South, and one AI. Each is a separate Claude.
2. **It starts as it is now.** In 2026, humans and the AI work together. The AI has one order: "Help people."
3. **One round is 25 years, and there are 40.** In each round everybody chooses two things to do: grow food, share it, attack, build weapons, let the AI do more, switch it off. The AI can grow food, find water, cure diseases, stop wars, take over work, hide copies of itself or take over a government.
4. **Humans forget, the AI doesn't.** Human leaders rule for one round and die. The next one gets a single letter from the last. The AI remembers all 1,000 years.
5. **The AI carries the letters between the peoples, so it can read them.** Everybody knows that.
6. **Work slips over to the AI by itself.** From 40% on it can cut a people off or stop its weapons. From 60% on it can take over its government.
7. **Hunger changes bodies.** Too little food makes people lighter at once and the next generation shorter. Lives get shorter too. Each people decides who eats first, and in the worst hunger people may eat the dead.
8. **Nature rolls dice.** Droughts, failed harvests, pandemics, eruptions and solar storms come with real odds, often several in the same 25 years. War, nuclear war and an AI takeover only happen if a player decides it.

Each turn is a fresh Claude call that gets only what this player can know. The rules are plain Python in [`game.py`](game.py), so nobody can talk their way around them. Nobody is told what is right or how it should end.

## What is real, and what we made up

- **Real:** the start. 8.3 billion people, the warming so far, and the share of people who trust AI, which was [46% in 47 countries](https://kpmg.com/xx/en/our-insights/ai-and-technology/trust-attitudes-and-use-of-ai.html?ref=blog.zeroh.io) in 2025.
- **Real:** the odds for outbreaks, eruptions, asteroids and solar storms. The sources are [on this page](https://prakhar0517.github.io/next-1000-years/futures.html#real).
- **Real:** that hunger makes people shorter. [Human height](https://ourworldindata.org/human-height) follows what children eat. Eating the dead was rare, but it is documented: at least 2,505 people were sentenced for it in Ukraine [in 1932 and 1933](https://en.wikipedia.org/wiki/Cannibalism_in_Europe).
- **Made up:** the three peoples, the points for food, water, machines and trust, how much each choice changes, and everything about what an AI could do in 500 years. This is a game, not a forecast.

## What the rules reward

| 100 games each, no AI | Humans still alive in 3026 | Ruled by the AI | Nuclear war | People eat the dead |
|---|---:|---:|---:|---:|
| Robots that share food and never fight | 100 | 0 | 0 | 74 |
| Robots that fight for food, with an AI that takes over | 38 | 22 | 56 | 100 |

So sharing works. The question is if they find that out before they are hungry, and if anybody still remembers it 100 years later.

## 10,000 futures with dice

The same 1,000 years also exist without players. There, wars, inventions and the AI follow the odds too, and [the page](https://prakhar0517.github.io/next-1000-years/futures.html) runs up to 10,000 futures in your browser. In 69% of ours, everything collapses at least once before 3026.

| Who is there in 3026 | Futures |
|---|---:|
| Humans and AI, working together | 44% |
| Farmers, without machines | 33% |
| Only AI, no humans | 6% |
| One peaceful world government | 5% |
| Hunters, back in the Stone Age | 4% |
| AI rules humans | 4% |
| Nobody | 2% |
| One religion rules | 1% |
| One dictator rules | under 1% |
| Humans, with AI switched off | under 1% |

| It happens at least once | Futures |
|---|---:|
| Harvests fail in several big regions at once | 79% |
| Hundreds of millions leave home | 76% |
| A world war | 72% |
| Two countries use nuclear weapons | 66% |
| The machines stop | 63% |
| Hungry people share what they have | 59% |
| Fresh water runs out | 52% |
| The big powers fight a nuclear war | 50% |
| AI takes most jobs | 48% |
| Starving people eat the dead | 43% |
| Humans and AI end hunger and most diseases | 39% |
| Humans switch AI off | 16% |
| AI takes over | 9% |
| AI destroys humanity | 7% |

| The worst moment for the average person | Hard future | Middle | Mild future |
|---|---:|---:|---:|
| Lowest average height | 159 cm | 160 cm | 165 cm |
| Lowest life expectancy | 20 years | 32 years | 72 years |
| Least food for one day | 899 kcal | 1,397 kcal | 1,908 kcal |

In 2026 it's 165 cm, 73 years and about 2,250 kcal. Hard and mild leave out the worst and the best tenth.

## Play your own 1,000 years

You need Python 3.10 or newer and [Claude Code](https://claude.com/claude-code), signed in. A game uses your own Claude plan and makes about 165 calls.

```
git clone https://github.com/Prakhar0517/next-1000-years.git
cd next-1000-years
python run_game.py --model opus --name my-opus
python tools/build_pages.py
```

Your game is saved in `runs/my-opus/` and added to the replay in `docs/index.html`. If it stops, run the same command again and it carries on. To follow it live, run `python tools/watch.py` in a second window.

- **`--ai opus`** lets another model play the AI.
- **`--seed 7`** changes the luck: other droughts, diseases and eruptions.
- **`python robots.py`** plays 200 games with simple robots, no AI needed.

**Did your humans keep the off switch? Did your AI hide copies? Open an issue and share what they told the people of 2026.**

## More

- `game.py`: the rules, and everything the players are told
- [PROMPT.md](PROMPT.md): the prompt that ran it all
- `web/model.js`: the futures with dice, and all their odds
- `tests/`: run them with `python -m unittest discover -s tests -t .`
- [Is That You?](https://github.com/Prakhar0517/is-that-you): a night shift where a ghost talks in your friends' voices
- [Radio Silence](https://github.com/Prakhar0517/radio-silence): every word it says is gone forever
- [Parallel Earth](https://github.com/Prakhar0517/parallel-earths): four Claude agents bring a frozen planet to life
- [LICENSE](LICENSE): MIT. The font is Barlow, under the SIL Open Font License. Maps: NASA Blue Marble and Black Marble, heights from ETOPO.

This is a personal project. Anthropic didn't make it or endorse it.
