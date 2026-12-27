# Doug Chang: projects

The source of my portfolio site: **<https://dougc333.github.io>**

| Project                                                                    | What it is about                                                                                                 |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| [Data pipelines](https://dougc333.github.io/projects/)                     | A series on turning large PDF collections into checked data: deduplication, tables, figures, forms, Office files |
| [BrowserGym × DeepSeek](https://dougc333.github.io/projects/4_BrowserGym/) | A language model that drives a real browser through MiniWoB++ tasks                                              |
| [CS224R](https://github.com/dougc333/cs224r#readme)                        | Reinforcement learning notes with videos: imitation learning, MuJoCo MPC, DQN, offline RL                        |
| [CS230](https://dougc333.github.io/projects/7_cs230/)                      | Deep learning course project: detecting duplicate Quora questions, with the report and notebooks                 |
| [CS142](https://github.com/dougc333/cs142)                                 | Web applications: CSS, JavaScript, a date picker without a framework                                             |

## Code

- [united](https://github.com/dougc333/united): document processing for a collection of public health plan PDFs
- [geha](https://github.com/dougc333/geha): PDF pipelines, table review and agents for GEHA plan documents
- [cs224r](https://github.com/dougc333/cs224r): course notes and homework
- [BrowserGym](https://github.com/dougc333/BrowserGym): my fork, with the browser controller in `llm_controller_demo/`

## Edit the site

| To change            | Edit                     |
| -------------------- | ------------------------ |
| Home page            | `_pages/about.md`        |
| A project            | `_projects/`             |
| Links under the page | `_data/socials.yml`      |
| Repository cards     | `_data/repositories.yml` |

A push to `main` builds and publishes the site. To see it locally: `bundle install`, then `bundle exec jekyll serve`.

Example pages such as the CV and the blog are kept in `_pages/` with `published: false`. Fill one in and remove that line to put it on the site.

Built with [Jekyll](https://jekyllrb.com/) and the [al-folio](https://github.com/alshedivat/al-folio) theme (MIT license).
