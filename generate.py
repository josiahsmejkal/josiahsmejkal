img = lambda f: f'<img src="./{f}.svg" width="100%" alt="{f}">'
half = '<img src="./stats.svg" width="49%" alt="Stats"> <img src="./languages.svg" width="49%" alt="Languages">'

# GitPulse Badge
gitpulse_badge = """
<p align="center">

[![GitPulse](https://gitpluse.vercel.app/api/badge/josiahsmejkal)](https://gitpluse.vercel.app/u/josiahsmejkal)

</p>
"""

readme = f"""
<p align="center"><img src="./header.svg" width="100%" alt="header"></p>

{gitpulse_badge}

<p align="center"><img src="./about.svg" width="100%" alt="about"></p>

<p align="center"><img src="./tech.svg" width="100%" alt="tech"></p>

<p align="center">
<img src="./stats.svg" width="49%" alt="Stats">
<img src="./languages.svg" width="49%" alt="Languages">
</p>

<p align="center"><img src="./contributions.svg" width="100%" alt="contributions"></p>

<p align="center"><img src="./projects.svg" width="100%" alt="projects"></p>

<p align="center">
{" ".join(links)}
</p>

<p align="center">
{" ".join(btn)}
</p>

<p align="center"><img src="./footer.svg" width="100%" alt="footer"></p>
"""

with open("README.md", "w", encoding="utf-8") as f:
    f.write(readme.strip() + "\n")
