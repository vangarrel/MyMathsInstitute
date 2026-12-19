# Sources and reuse

The collection uses the repository's [MIT licence](LICENSE). Keep the accompanying licences and notices when redistributing included third-party work.

- **Elephant–Goldfish.** The research prompt adapts Dave Rensin's method. The directory `third_party/egm/` is the OpenAI runtime distribution generated with Google's release packager from tag `v0.1.1`, commit `dea7761de06ce5b51c177ebb9bba0469f24af5a4`. Its skills, reviewers, standards and documentation carry their own Apache 2.0 licence. [Essay](https://research.google/pubs/elephants-goldfish-and-the-new-golden-age-of-software-engineering/) · [Pinned upstream source](https://github.com/google/elephant-goldfish-model/tree/dea7761de06ce5b51c177ebb9bba0469f24af5a4) · [Included licence](third_party/egm/LICENSE)
- **Labyrinth exploration.** The geometry skill adapts Bartosz Naskręcki's *Labyrinth exploration*, release 1.1.0. The adaptation retains the upstream MIT notice. [Pinned upstream source](https://github.com/nasqret/labyrinth-exploration/tree/019a93da59313e697dc6f28bcfe1588a376c7565) · [Included licence](.agents/skills/labyrinth-exploration/LICENSE)
- **Proof Council.** The proof and writing skills adapt [ETH SRI ProofCouncil](https://github.com/eth-sri/proof-council), particularly its [author and critic workflow, lines 55–175](https://github.com/eth-sri/proof-council/blob/1fcd5e51df23a3e458048da8c3b51da3a739ca50/configs/workflows/author_critic.yaml#L55-L175). The [local procedure](.agents/skills/discover-prove-math/references/author-critic.md) describes how to check a proof across revisions and on a fresh reading.
- **MathWorld.** The optional vocabulary and experiment guides concern the research of Daattavya Aggarwal, Oisin Kim, Carl Henrik Ek and Challenger Mishra. They describe a separately supplied `mathworld-rl` runtime. [Research paper](https://arxiv.org/abs/2603.04528)

The main research prompt is a verbatim copy of the supplied template. The project skills retain their reusable references, scripts and interface settings. The public edition omits case files from individual manuscripts and uses a self-contained worked example for the optional vocabulary. Follow the source citations inside each skill when reusing a mathematical argument.

## Acknowledgements

I thank Cesar Contreras for extensive discussions on agentic AI.
