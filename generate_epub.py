#!/usr/bin/env python3
"""Generate EPUB from The Claude Code Handbook."""

import os
import re
import urllib.request
import uuid
from pathlib import Path

from ebooklib import epub

WORKSPACE = Path(__file__).parent
IMAGES_DIR = WORKSPACE / "images"
IMAGES_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Image catalog – every content image from the article in order of appearance
# ---------------------------------------------------------------------------
IMAGE_CATALOG = [
    ("cover.png", "https://cdn.hashnode.com/uploads/covers/5e1e335a7a1d3fcc59028c64/f9a4a36f-875f-4937-b39b-13f41eab0a75.png"),
    ("author.jpeg", "https://cdn.hashnode.com/res/hashnode/image/upload/v1723152184433/Kh2F8p0oh.jpeg"),
    # Chapter headers
    ("ch01_header.jpg", "https://picsum.photos/seed/chapter1/1200/400"),
    ("ch02_header.jpg", "https://picsum.photos/seed/chapter2/1200/400"),
    ("ch03_header.jpg", "https://picsum.photos/seed/chapter3/1200/400"),
    ("ch04_header.jpg", "https://picsum.photos/seed/chapter4/1200/400"),
    ("ch05_header.jpg", "https://picsum.photos/seed/chapter5/1200/400"),
    ("ch06_header.jpg", "https://picsum.photos/seed/chapter6/1200/400"),
    ("ch07_header.jpg", "https://picsum.photos/seed/chapter7/1200/400"),
    ("ch08_header.jpg", "https://picsum.photos/seed/chapter8/1200/400"),
    ("ch09_header.jpg", "https://picsum.photos/seed/chapter9/1200/400"),
    ("ch10_header.jpg", "https://picsum.photos/seed/chapter10/1200/400"),
    ("ch11_header.jpg", "https://picsum.photos/seed/chapter11/1200/400"),
    ("ch12_header.jpg", "https://picsum.photos/seed/chapter12/1200/400"),
    ("ch13_header.jpg", "https://picsum.photos/seed/chapter13/1200/400"),
    ("ch14_header.jpg", "https://picsum.photos/seed/chapter14/1200/400"),
    ("ch15_header.jpg", "https://picsum.photos/seed/chapter15/1200/400"),
    ("ch16_header.jpg", "https://picsum.photos/seed/chapter16/1200/400"),
    ("ch17_header.jpg", "https://picsum.photos/seed/chapter17/1200/400"),
    ("ch18_header.jpg", "https://picsum.photos/seed/chapter18/1200/400"),
    ("ch19_header.jpg", "https://picsum.photos/seed/chapter19/1200/400"),
    ("ch20_header.jpg", "https://picsum.photos/seed/chapter20/1200/400"),
    ("ch21_header.jpg", "https://picsum.photos/seed/chapter21/1200/400"),
    ("ch22_header.jpg", "https://picsum.photos/seed/chapter22/1200/400"),
    ("ch23_header.jpg", "https://picsum.photos/seed/chapter23/1200/400"),
    ("ch24_header.jpg", "https://picsum.photos/seed/chapter24/1200/400"),
    ("ch25_header.jpg", "https://picsum.photos/seed/chapter25/1200/400"),
    # Screenshots & in-article images
    ("diff_view.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450372/nveiz5viekwzy0syue81.png"),
    ("vscode_ext_search.jpg", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450398/yfyweplqjhb8kp3j1ohp.jpg"),
    ("cc_icon_activity.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450364/zmtqp79kuujulnf5nohq.png"),
    ("empty_side_panel.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450369/lm22je4xc4dbzfw32z6o.png"),
    ("first_prompt.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450366/t344t6vua9ttf6sfn3sq.png"),
    ("plan_mode_output.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450385/qhsdyrglgtex4ffd9sic.png"),
    ("generated_html.gif", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450376/repz9nmalciyupzxw4p2.gif"),
    ("underspec_vs_spec.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450389/zxcbnirpxy8mezetgqbt.png"),
    ("plan_mode_button.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450384/jnx8iaptfvqh5gzp3hjz.png"),
    ("plan_mode_detail.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450374/sjhn2dk2tz2tdqouclte.png"),
    ("diff_single_feature.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450373/j2xawotofpz70wsumrvv.png"),
    ("permissions_toggle.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450382/vr7dzinokvwf2devzxkq.png"),
    ("shift_tab_shortcut.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450388/l6gv5xs5nvty5znotidf.png"),
    ("context_usage.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450370/v9gfdbzwt4pmkfgycecf.png"),
    ("session_files_sidebar.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450386/p2inh8dukuomcei47llp.png"),
    ("mcp_command_list.jpg", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450378/gozp1kjn99oyqjz1r030.jpg"),
    ("github_mcp_action.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450380/oqnjdsya3z969sahcvea.png"),
    ("parallel_sessions.png", "https://res.cloudinary.com/dc6qud7v9/image/upload/v1774450381/vcbjireiujfwhbwzuzcx.png"),
]

# ---------------------------------------------------------------------------
# Download images
# ---------------------------------------------------------------------------
def download_images():
    """Download all images to the local images/ directory."""
    for fname, url in IMAGE_CATALOG:
        dest = IMAGES_DIR / fname
        if dest.exists() and dest.stat().st_size > 100:
            print(f"  [skip] {fname}")
            continue
        print(f"  [download] {fname} ...")
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                dest.write_bytes(resp.read())
        except Exception as e:
            print(f"    WARN: {e}")

# ---------------------------------------------------------------------------
# Helper: wrap image filename → epub image ref
# ---------------------------------------------------------------------------
def img(fname, alt=""):
    return f'<div class="img-container"><img src="images/{fname}" alt="{alt}"/></div>'

def header_img(chapter_num):
    fname = f"ch{chapter_num:02d}_header.jpg"
    return img(fname, f"Chapter {chapter_num}")

# ---------------------------------------------------------------------------
# Stylesheet
# ---------------------------------------------------------------------------
STYLESHEET = """
body {
    font-family: Georgia, "Times New Roman", serif;
    line-height: 1.7;
    margin: 1em;
    color: #1a1a1a;
}
h1 {
    font-size: 1.8em;
    margin-top: 1.5em;
    margin-bottom: 0.5em;
    page-break-before: always;
}
h2 {
    font-size: 1.4em;
    margin-top: 1.3em;
    margin-bottom: 0.4em;
}
h3 {
    font-size: 1.15em;
    margin-top: 1em;
}
h4 {
    font-size: 1.05em;
    margin-top: 0.8em;
}
p {
    margin: 0.6em 0;
    text-align: justify;
}
blockquote {
    border-left: 3px solid #6366f1;
    margin: 1em 0;
    padding: 0.5em 1em;
    font-style: italic;
    background: #f8f8fc;
}
pre {
    background: #f4f4f4;
    border: 1px solid #ddd;
    border-radius: 4px;
    padding: 0.8em;
    font-size: 0.85em;
    overflow-x: auto;
    white-space: pre-wrap;
    word-wrap: break-word;
    font-family: "Courier New", monospace;
}
code {
    font-family: "Courier New", monospace;
    font-size: 0.9em;
    background: #f0f0f0;
    padding: 0.1em 0.3em;
    border-radius: 2px;
}
pre code {
    background: none;
    padding: 0;
}
table {
    border-collapse: collapse;
    width: 100%;
    margin: 1em 0;
    font-size: 0.9em;
}
th, td {
    border: 1px solid #ccc;
    padding: 0.5em 0.7em;
    text-align: left;
}
th {
    background: #f0f0f0;
    font-weight: bold;
}
ul, ol {
    margin: 0.5em 0;
    padding-left: 1.5em;
}
li {
    margin: 0.3em 0;
}
.img-container {
    text-align: center;
    margin: 1em 0;
}
.img-container img {
    max-width: 100%;
    height: auto;
}
.title-page {
    text-align: center;
    padding-top: 3em;
}
.title-page h1 {
    font-size: 2.2em;
    page-break-before: auto;
}
.title-page .subtitle {
    font-size: 1.1em;
    color: #555;
    margin-top: 0.5em;
}
.title-page .author {
    margin-top: 2em;
    font-size: 1.2em;
}
.title-page .date {
    margin-top: 0.5em;
    font-size: 0.95em;
    color: #777;
}
.toc-list {
    list-style: none;
    padding-left: 0;
}
.toc-list li {
    padding: 0.3em 0;
}
.toc-list a {
    text-decoration: none;
    color: #333;
}
"""

# ---------------------------------------------------------------------------
# Chapter content
# ---------------------------------------------------------------------------

def title_page():
    return f"""
<div class="title-page">
  {img("cover.png", "Cover")}
  <h1>The Claude Code Handbook</h1>
  <p class="subtitle">A Professional Introduction to Building with AI-Assisted Development</p>
  <p class="author">by Vahe Aslanyan</p>
  <p class="date">March 2026 &mdash; freeCodeCamp</p>
</div>
"""


def preface():
    return f"""
<h1>Preface</h1>

<blockquote>&ldquo;I have never enjoyed coding as much as I do today &mdash; because I no longer have to deal with the minutia.&rdquo; &mdash; <strong>Boris Cherny</strong>, Head of Claude Code, Anthropic</blockquote>

<p>This handbook is a complete, professional introduction to Claude Code, Anthropic&rsquo;s AI-powered software development agent &ndash; and to the practice of building software with it.</p>

<p>Claude Code isn&rsquo;t a smarter autocomplete. It&rsquo;s an agent: a system that reads your codebase, reasons about what needs to be done, writes and edits files, runs commands, and works through a task from start to finish &ndash; with you directing it, verifying its output, and making the decisions that require judgment.</p>

<p>This handbook covers everything from installation and first sessions to parallel agent workflows, MCP integrations, and autonomous loops. It&rsquo;s organized to build competency progressively. The goal is not to make you familiar with Claude Code. It&rsquo;s to make you capable with it.</p>

<h2>What You Will Learn</h2>
<ul>
<li><strong>Build real applications from scratch</strong> &ndash; not toy projects, but working software you intend to deploy and use</li>
<li><strong>Stop waiting on developers</strong> &ndash; take ideas from concept to working prototype yourself</li>
<li><strong>Ship features in hours instead of weeks</strong> &ndash; structure sessions with Plan Mode, feature-by-feature building, and prompt discipline</li>
<li><strong>Keep projects alive across dozens of sessions</strong> &ndash; manage context windows and maintain continuity</li>
<li><strong>Connect your tools</strong> &ndash; link Claude Code to GitHub, Notion, Slack, Google Workspace via MCP</li>
<li><strong>Work like a team of one</strong> &ndash; run parallel agent workflows</li>
<li><strong>Avoid the mistakes that waste days</strong> &ndash; use autonomous loops safely</li>
<li><strong>Produce code you can stand behind</strong> &ndash; review and verify AI-generated output to a professional standard</li>
</ul>

<h2>Who This Is For</h2>
<h3>1. Developers who want to operate at a different scale</h3>
<p>If you&rsquo;ve been writing software for years, Claude Code is not a replacement for your skills &ndash; it&rsquo;s a multiplier. The developers getting the most from it are using it to run parallel sessions, delegate entire feature workstreams, and ship at a rate previously impossible without additional headcount.</p>

<h3>2. Founders, product people, and domain experts</h3>
<p>Claude Code removes the coding barrier. That barrier was previously significant: for non-technical people, it was often the thing that made building impossible to begin. What remains yours: understanding the problem, deciding what to build, talking to users, and getting it in front of the people it&rsquo;s meant for.</p>

<h3>3. Anyone who has an idea they have been unable to act on</h3>
<p>If the thing that has blocked you is specifically the code, then this handbook is for you. No prior programming experience is required to begin.</p>

<h2>Why This Skill Matters</h2>
<p>As of early 2026, Claude Code authors 4% of all global GitHub commits. Engineers at Spotify have not written code manually since December. Anthropic&rsquo;s own team ships 10&ndash;30 pull requests per day per engineer, every one generated by Claude. The skill of directing, evaluating, and building with AI tools is already one of the most valuable capabilities a professional can hold.</p>
"""


def ch01():
    return f"""
<h1>Chapter 1: The Context That Made Claude Code Necessary</h1>
{header_img(1)}

<p>Software development has historically been access-restricted. Building a working application required either years of technical training or a funded team of engineers. The knowledge barrier was steep, the required time investment was significant, and the population of people who could build was correspondingly small.</p>

<p>This constraint began to erode with the emergence of large language models capable of generating functional code from natural-language descriptions. What started as an augmentation of individual developers has become a structural transformation of how software is built.</p>

<p>As of early 2026, the scale of this shift is measurable and substantial. The ability to build software is becoming accessible to a broader range of people &ndash; not because the underlying complexity has been eliminated, but because much of the mechanical translation between intent and implementation can now be delegated to an AI agent.</p>

<p>What this unlocks, in human terms, is closer to what the printing press unlocked for written communication: a dramatic expansion of who can participate.</p>

<blockquote>&ldquo;I imagine a world where everyone is able to program. Anyone can just build software anytime.&rdquo; &mdash; Boris Cherny</blockquote>

<p>This handbook exists to help you become a capable participant in that transition.</p>
"""


def ch02():
    return f"""
<h1>Chapter 2: Anthropic &mdash; Background and Purpose</h1>
{header_img(2)}

<h2>Founding and Mission</h2>
<p>Anthropic was founded in 2021 by Dario Amodei, Daniela Amodei, and several colleagues who had previously worked at OpenAI. The founding motivation was a principled disagreement about how AI development should proceed.</p>

<p>The founders believed that building powerful AI systems without a rigorous, primary commitment to safety constitutes one of the most consequential risks humanity has introduced. Their response was to establish an organization whose central purpose is to develop AI capability and AI safety in parallel.</p>

<p>Three of Anthropic&rsquo;s co-founders co-authored the original scaling laws paper, one of the foundational documents of modern AI research.</p>

<h2>What Safety Means in Practice</h2>
<p>At Anthropic, safety research manifests across multiple layers. The deepest is <strong>mechanistic interpretability</strong>: the scientific effort to understand what is actually happening inside a model at the level of individual computational components.</p>

<blockquote>&ldquo;We can identify a neuron related to deception. We are starting to get to the point where we can monitor it and understand that it&rsquo;s activating.&rdquo; &mdash; Boris Cherny</blockquote>

<p>Before public release, Claude Code ran internally at Anthropic for four to five months, with behavior studied carefully before any external release.</p>

<h2>Scale and Influence</h2>
<p>By early 2026, Anthropic reached a valuation of over $350 billion. Claude Code is reported to generate over $2 billion in annual revenue and continues to accelerate: daily active users doubled in the month prior to this writing.</p>

<p>The company&rsquo;s models, particularly Claude Sonnet 4.6 and Claude Opus 4.6, are the current standard for serious AI-assisted software development.</p>
"""


def ch03():
    return f"""
<h1>Chapter 3: The Claude Model Family</h1>
{header_img(3)}

<p>Claude Code is powered by Anthropic&rsquo;s Claude models. The models are the intelligence underlying the system.</p>

<h2>Claude Sonnet 4.6</h2>
<p>Anthropic&rsquo;s mid-tier model. It delivers strong performance across coding tasks at a meaningfully lower cost per token than Opus. Sonnet 4.6 represents the inflection point at which Claude Code became broadly useful.</p>

<h2>Claude Opus 4.6</h2>
<p>Anthropic&rsquo;s most capable model. It achieves a time horizon of approximately 14.5 hours at 50% task completion rate.</p>

<blockquote>&ldquo;Because a less capable model is less intelligent, it requires more tokens to do the same task. It is not obvious that using a cheaper model is actually cheaper. Often, the most capable model is cheaper and less token-intensive because it completes the task faster with less correction.&rdquo; &mdash; Boris Cherny</blockquote>

<p>Opus 4.6 is Anthropic&rsquo;s first ASL-3 class model &ndash; a designation in their safety classification framework applied to models of sufficient power that the most rigorous safety protocols are warranted.</p>

<h2>Claude Haiku</h2>
<p>Anthropic&rsquo;s lightest model: fast, inexpensive, and suited to simple tasks. For Claude Code work, Haiku is rarely the right choice.</p>

<h2>Model Selection Guide</h2>
<table>
<tr><th>Task Characteristics</th><th>Recommended Model</th></tr>
<tr><td>Initial exploration, learning Claude Code</td><td>Sonnet 4.6</td></tr>
<tr><td>Moderate complexity development work</td><td>Sonnet 4.6</td></tr>
<tr><td>Complex architectural decisions</td><td>Opus 4.6</td></tr>
<tr><td>Extended autonomous sessions</td><td>Opus 4.6</td></tr>
<tr><td>Multi-agent parallel workflows</td><td>Opus 4.6</td></tr>
<tr><td>Simple lookups, trivial queries</td><td>Haiku</td></tr>
</table>
"""


def ch04():
    return f"""
<h1>Chapter 4: What Claude Code Is</h1>
{header_img(4)}

<h2>The Distinction from Conversational AI</h2>
<p>A conversational AI system produces text in response to text. Claude Code is categorically different. It is an <strong>agent</strong>: an AI system equipped with tools that allow it to act. It reads the files in your project, writes and modifies those files, executes terminal commands, installs packages, runs tests, searches the web, commits to version control, opens pull requests.</p>

<h2>The Agent Architecture</h2>
<p>Most AI-powered development tools are built by constraining the model. Claude Code&rsquo;s architecture inverts this. As Boris Cherny describes it: &ldquo;The product is the model.&rdquo; The approach is to expose the model as directly as possible, with a minimal set of tools, and allow the model to determine the best approach.</p>

<h2>Where Claude Code Runs</h2>
<ul>
<li>Terminal (Mac, Windows, Linux)</li>
<li>VS Code extension</li>
<li>Claude desktop application (Code tab)</li>
<li>Claude iOS and Android applications</li>
<li>GitHub integration (automated code review and PR management)</li>
<li>Slack integration</li>
</ul>

<h2>Current Impact</h2>
<ul>
<li>4% of all global GitHub commits are authored by Claude Code (early 2026)</li>
<li>Projected to reach 20% of all commits by end of 2026</li>
<li>Anthropic&rsquo;s daily active users doubled in the preceding month</li>
<li>Engineering productivity at Anthropic has increased 200%</li>
<li>100% of pull requests at Anthropic are reviewed by Claude before human review</li>
</ul>

<blockquote>&ldquo;It&rsquo;s not just going up &ndash; it&rsquo;s going up faster and faster.&rdquo; &mdash; Boris Cherny</blockquote>
"""


def ch05():
    return f"""
<h1>Chapter 5: Why the Development Community Required This</h1>
{header_img(5)}

<h2>The Mechanical Burden</h2>
<p>Professional software development involves significant mechanical work: looking up documentation, writing boilerplate, setting up connections, decoding error messages, searching for already-solved problems, writing tests for known behavior, managing dependency conflicts.</p>

<p>Claude Code eliminates this overhead. The mechanical translation is handled by the agent. What remains for the engineer is judgment: what to build, how to architect it, whether it is correct.</p>

<h2>The Access Barrier</h2>
<p>Beyond the tedium experienced by professional developers, there is the structural barrier facing everyone else. Claude Code redistributes the capacity to build. A product manager, a scientist, a business owner with a clear idea can now begin building.</p>

<h2>The Feedback Loop Problem</h2>
<p>The distance between a specification and its implementation &ndash; the specification gap &ndash; is one of the chronic sources of friction in engineering teams. With Claude Code, that gap narrows substantially. The feedback cycle collapses from days to minutes.</p>
"""


def ch06():
    return f"""
<h1>Chapter 6: Installation and Initial Setup</h1>
{header_img(6)}

<h2>Step 1: Set Up a Claude Account</h2>
<ol>
<li>Navigate to <strong>claude.ai</strong> in a browser</li>
<li>Select &ldquo;Sign Up&rdquo; and create an account</li>
<li>Confirm your email address</li>
<li>Your account is now active</li>
</ol>

<h2>Step 2: Select a Subscription Plan</h2>
<h3>Claude Pro: $20 per month</h3>
<p>Access to Claude&rsquo;s models with a daily usage limit. Sufficient for learning.</p>

<h3>Claude Max: $100 or $200 per month</h3>
<p>Substantially increases or effectively removes usage limits. At $200, Anthropic&rsquo;s own team never encounters the ceiling.</p>

<h2>Step 3: Access the Installation Documentation</h2>
<p>Navigate to <strong>code.claude.ai</strong>. This provides installation commands for Mac, Linux (via npm), and Windows (via PowerShell), plus links to IDE extensions.</p>
"""


def ch07():
    return f"""
<h1>Chapter 7: VS Code and the Claude Code Extension</h1>
{header_img(7)}

<h2>Why VS Code</h2>
<p>Visual Studio Code holds over 70% market share among developers. The Claude Code extension provides a graphical interface to the same underlying agent you would access through a terminal.</p>

{img("diff_view.png", "Diff View of Proposed Edit")}
<p><em>Diff view showing proposed edits &ndash; additions in green, removals in red.</em></p>

<h2>Installing VS Code</h2>
<ol>
<li>Navigate to <strong>code.visualstudio.com</strong></li>
<li>Download the installer for your operating system</li>
<li>Run the installer and accept defaults</li>
<li>Launch VS Code</li>
</ol>

<h2>Installing the Claude Code Extension</h2>
<ol>
<li>Open the Extensions panel in the left sidebar</li>
<li>Search for <strong>Claude Code</strong></li>
<li>Select the official Anthropic extension</li>
<li>Click Install</li>
</ol>

{img("vscode_ext_search.jpg", "VS Code Extensions Search")}

{img("cc_icon_activity.png", "Claude Code Icon in Activity Bar")}

<h2>Opening a Project</h2>
<p>Create a folder for your project and open it in VS Code via <strong>File &rarr; Open Folder</strong>. Click the Claude Code icon to open the panel.</p>

{img("empty_side_panel.png", "Empty Claude Code Side Panel")}

<h2>Initial Configuration</h2>
<p>Type <code>/model</code> to select your model. Type <code>/permissions</code> to review permissions. Type <code>/help</code> for all available commands.</p>
"""


def ch08():
    return f"""
<h1>Chapter 8: Subscriptions, Token Costs, and Usage</h1>
{header_img(8)}

<h2>What Tokens Are</h2>
<p>Every interaction consumes tokens. A token corresponds roughly to three-quarters of a word. Token consumption accumulates across a session.</p>

<h2>Where Token Consumption Accumulates</h2>
<p>The kind of work Claude Code is built for can consume tens of thousands of tokens in a single session. Advanced users running multiple parallel agents consume far more.</p>

<h2>The Cost of Capability Reduction</h2>
<blockquote>&ldquo;Don&rsquo;t try to optimize too early. Give engineers as many tokens as they need. At the point where something is proven and scaling, then optimize. Not before.&rdquo; &mdash; Boris Cherny</blockquote>

<h2>Practical Guidance</h2>
<table>
<tr><th>Profile</th><th>Plan</th></tr>
<tr><td>Learning, initial projects</td><td>Pro ($20)</td></tr>
<tr><td>Regular personal development</td><td>Max ($100)</td></tr>
<tr><td>Professional, sustained use</td><td>Max ($200)</td></tr>
<tr><td>Team or API-level usage</td><td>Anthropic API (usage-based)</td></tr>
</table>
"""


def ch09():
    return f"""
<h1>Chapter 9: Working in Your First Session</h1>
{header_img(9)}

<h2>Beginning Simply</h2>
<p>The appropriate starting point is a project with immediately visible output. A minimal first task:</p>

<pre><code>Build a personal homepage. Include a name, a short biographical description,
and links to LinkedIn and Twitter. The design should be clean and dark-themed.
Use HTML and CSS only &mdash; no JavaScript frameworks.</code></pre>

{img("first_prompt.png", "Claude Code with First Prompt")}

<p>Claude Code will assess the request, formulate a plan, request permission to create files, write them, and confirm what was produced.</p>

{img("plan_mode_output.png", "Claude Code Plan Mode Output")}

{img("generated_html.gif", "Generated index.html File")}

<h2>Learning Through Iteration</h2>
<p>Proficiency with Claude Code develops through use, not through reading. Each cycle of prompt, output, and refinement builds judgment about how to specify intent clearly, evaluate output, and correct course efficiently.</p>
"""


def ch10():
    return f"""
<h1>Chapter 10: Prompt Discipline &mdash; Inputs Determine Outputs</h1>
{header_img(10)}

<h2>The Core Principle</h2>
<p>Poor results from Claude Code are almost never attributable to model incapability. They are attributable to underspecified prompts. The gap is not between what Claude can do and what you need. It is between what Claude knew and what it needed to know.</p>

<h2>What Specification Requires</h2>
<p><strong>Underspecified:</strong></p>
<pre><code>Build a task management app.</code></pre>

<p><strong>Adequately specified:</strong></p>
<pre><code>Build a task management application for a three-person team. Requirements:

1. Tasks have a title, optional description, due date, and priority level (low, medium, high)
2. Each task can be assigned to one of three hardcoded users: Alice, Bob, or Carol
3. Tasks can be marked complete, with the completion timestamp recorded
4. The task list can be filtered by assignee or by priority
5. All data persists in localStorage &mdash; no backend required
6. Interface: clean, light theme; no external CSS frameworks

Technology: HTML, CSS, vanilla JavaScript only.</code></pre>

{img("underspec_vs_spec.png", "Underspecified vs Well-Specified Prompt")}

<h2>Explicit Over Implicit</h2>
<p>State what you want Claude to do even when it seems obvious. Implicit expectations are expectations that are frequently not met. Explicit instructions are instructions that are consistently followed.</p>

<h2>The Specificity Standard</h2>
<p>A practical test: if a competent engineer read your prompt with no other context, could they build exactly what you have in mind? If not, the prompt is not yet specific enough.</p>
"""


def ch11():
    return f"""
<h1>Chapter 11: Planning as a Core Practice</h1>
{header_img(11)}

<h2>Why Planning Determines Outcomes</h2>
<p>A well-specified plan, reviewed and approved before any code is written, produces three effects: Claude invests its reasoning in the right problem; misalignments are caught before they are embedded in code; the resulting implementation is coherent.</p>

<p>Thirty minutes of structured planning frequently reduces a ten-hour build to three hours.</p>

<h2>Plan Mode</h2>
<p>In Plan Mode, Claude reasons through the task and produces a structured plan without writing a single line of code. Boris Cherny uses Plan Mode for approximately 80% of his sessions.</p>

<p>To activate Plan Mode:</p>
<ul>
<li>In the terminal: press <strong>Shift+Tab</strong> twice</li>
<li>In VS Code or the desktop app: click the Plan Mode button</li>
</ul>

{img("plan_mode_button.png", "Plan Mode Button in VS Code")}

{img("plan_mode_detail.png", "Example Plan Mode Detail")}

<h2>The Product Requirements Document</h2>
<p>The formal output of a planning session is a <strong>Product Requirements Document</strong> (PRD). A <code>PRD.md</code> file at the project root provides consistent context that persists across sessions.</p>

<h2>The Interview Approach</h2>
<pre><code>I want to build [project description]. Before writing any plan or code,
please interview me systematically &mdash; covering technical requirements,
feature specifications, UI decisions, data model, and any trade-offs I
should consider. Do not proceed to planning until the interview is complete.</code></pre>
"""


def ch12():
    return f"""
<h1>Chapter 12: Building Feature by Feature</h1>
{header_img(12)}

<h2>The Case for Incremental Development</h2>
<p>Each feature implemented is a unit of behavior that can be verified independently. Each verified feature is a stable platform from which the next feature can be built with confidence.</p>

<h2>The Build Cycle</h2>
<ol>
<li><strong>Specify the feature in detail</strong></li>
<li><strong>Enter Plan Mode and review the plan</strong></li>
<li><strong>Approve and release to implementation</strong></li>
<li><strong>Test the feature</strong></li>
<li><strong>Address any discrepancies</strong></li>
<li><strong>Confirm and advance</strong></li>
</ol>

{img("diff_single_feature.png", "Diff View of Single Feature Change")}

<h2>Appropriate Starting Projects</h2>
<table>
<tr><th>Project</th><th>Rationale</th></tr>
<tr><td>Personal homepage</td><td>Immediate visual feedback, single HTML/CSS file</td></tr>
<tr><td>Simple calculator</td><td>Concrete logic, verifiable output</td></tr>
<tr><td>Task list application</td><td>Multi-feature structure, foundational CRUD pattern</td></tr>
<tr><td>Static portfolio</td><td>Practical result, shareable immediately</td></tr>
<tr><td>Data display dashboard</td><td>Introduction to structured data and layout</td></tr>
</table>
"""


def ch13():
    return f"""
<h1>Chapter 13: How Claude Code Actually Works</h1>
{header_img(13)}

<h2>The Agent Loop</h2>
<p>At its core, Claude Code operates as a <strong>reasoning loop</strong>:</p>
<ol>
<li><strong>Receive input</strong>: a message from you, or the result of a previous tool call</li>
<li><strong>Reason</strong>: determine what action to take next</li>
<li><strong>Select a tool</strong>: choose which capability to invoke</li>
<li><strong>Execute the tool</strong>: take the action</li>
<li><strong>Observe the result</strong>: receive what the tool returned</li>
<li><strong>Reason again</strong>: determine the next action given the new information</li>
<li><strong>Repeat</strong>: until the task is complete or input is required</li>
</ol>

<h2>How Tool Calls Work</h2>
<table>
<tr><th>Tool</th><th>What It Does</th></tr>
<tr><td><code>read_file</code></td><td>Returns the contents of a file as text</td></tr>
<tr><td><code>write_file</code></td><td>Writes content to a file, creating it if it does not exist</td></tr>
<tr><td><code>edit_file</code></td><td>Applies a specific change to an existing file</td></tr>
<tr><td><code>run_command</code></td><td>Executes a shell command and returns stdout and stderr</td></tr>
<tr><td><code>list_directory</code></td><td>Returns the file and directory structure of a path</td></tr>
<tr><td><code>search_files</code></td><td>Searches file contents for a pattern</td></tr>
<tr><td><code>web_search</code></td><td>Queries the web and returns results</td></tr>
<tr><td><code>ask_user</code></td><td>Pauses and requests input from you</td></tr>
<tr><td><code>browser</code></td><td>Opens a browser and interacts with a web page</td></tr>
</table>

<h2>How Claude Reads a Codebase</h2>
<p>Claude does not automatically read all your files. It reads selectively, on demand. First, it issues <code>list_directory</code> on the root. Then it reads the files most likely to be relevant. The <code>CLAUDE.md</code> file is read first, always.</p>

<h2>How Claude Assembles Context for Each Step</h2>
<p>Each step constructs a <strong>context</strong> that includes the conversation history, all tool call results, all file contents read, the CLAUDE.md file, and any system instructions. There is no memory outside it.</p>

<h2>Why the Model&rsquo;s Judgment Matters</h2>
<p>This is the practical meaning of &ldquo;the product is the model.&rdquo; Claude Code&rsquo;s quality is the model&rsquo;s quality. The tools are consistent. The loop is consistent. What varies is the quality of reasoning at each decision point.</p>
"""


def ch14():
    return f"""
<h1>Chapter 14: Architecting Applications Well with Claude Code</h1>
{header_img(14)}

<h2>The Connection Between Structure and Prompt Quality</h2>
<p>Good structure is a productivity investment. A codebase that Claude Code can navigate efficiently produces higher-quality output in fewer tokens.</p>

<h2>The Single Responsibility Principle, Applied</h2>
<pre><code>src/
  components/      &mdash; UI components: each component renders one thing
  services/        &mdash; Business logic: each service owns one domain
  api/             &mdash; HTTP handlers: each handler manages one route group
  db/              &mdash; Data access: each module owns one entity
  utils/           &mdash; Pure utility functions: no side effects, no state
  config/          &mdash; All configuration: no configuration scattered elsewhere</code></pre>

<h2>Layer Separation as a Claude Code Multiplier</h2>
<ol>
<li><strong>Presentation layer</strong>: what the user sees. No business logic.</li>
<li><strong>Business logic layer</strong>: what the application does. No database knowledge.</li>
<li><strong>Data access layer</strong>: how data is stored. No business logic.</li>
<li><strong>Integration layer</strong>: connections to external services. Strictly isolated.</li>
</ol>

<h2>Naming and the Navigation Problem</h2>
<pre><code>## Naming Conventions

- Components: PascalCase, descriptive noun (UserProfileCard, TaskListItem)
- Services: camelCase, domain noun (authService, notificationService)
- Utilities: camelCase, descriptive of the concern (dateFormatters, currencyUtils)
- API handlers: camelCase, resource-oriented (userHandlers, taskHandlers)
- Test files: same name as the file being tested, with .test.js suffix</code></pre>

<h2>Defining Done in Your CLAUDE.md</h2>
<pre><code>## Definition of Done

A feature is complete when:

1. The specified behavior works correctly across all described scenarios
2. Edge cases identified in the specification are handled
3. All new functions have JSDoc comments
4. A corresponding unit test exists and passes
5. No linting errors are introduced
6. The feature works correctly at desktop and mobile viewport widths</code></pre>
"""


def ch15():
    return f"""
<h1>Chapter 15: Plan Mode, Edit Mode, and Operational Modes</h1>
{header_img(15)}

<h2>Plan Mode</h2>
<p>Claude reasons &ndash; it doesn&rsquo;t write. Use it to begin any task of non-trivial complexity.</p>
{img("plan_mode_button.png", "Plan Mode Button Location")}

<h2>Ask Before Edits</h2>
<p>This is the default mode. Before modifying any file, Claude presents the proposed change and requests explicit approval.</p>
{img("permissions_toggle.png", "Permissions Mode Selector Toggle")}

<h2>Automatic Edit Mode</h2>
<p>Claude writes files without asking for approval between each change. This is appropriate only after you&rsquo;ve reviewed and approved the plan.</p>

<blockquote>&ldquo;Once the plan looks good, I just let the model execute. I auto-accept edits after that. With Opus 4.6, it oneshots it correctly almost every time.&rdquo; &mdash; Boris Cherny</blockquote>

{img("shift_tab_shortcut.png", "Shift+Tab Shortcut for Plan Mode")}
"""


def ch16():
    return f"""
<h1>Chapter 16: Context Windows and Session Management</h1>
{header_img(16)}

<h2>The Context Window</h2>
<p>For Claude Opus 4.6, the context limit is 200,000 tokens &ndash; equivalent to roughly 150,000 words. In a long session, this fills faster than expected.</p>

<h2>The 50% Practice</h2>
<p>When context usage reaches 40&ndash;50%, begin a new session.</p>
{img("context_usage.png", "Context Usage Percentage Indicator")}

<h2>Cross-Session Continuity</h2>
<p>The solution is to make your project self-documenting using four continuity documents:</p>

<h3>CLAUDE.md &mdash; Project conventions and architecture context</h3>
<p>Read automatically at the start of every session.</p>

<h3>PRD.md &mdash; What is being built</h3>
<p>The authoritative answer to &ldquo;what should this system do.&rdquo;</p>

<h3>README.md &mdash; Current implementation status</h3>
<pre><code>## Implementation Status

### Completed
- [x] User authentication (JWT, register, login, logout)
- [x] Task creation and persistence (SQLite, full CRUD)
- [x] Task filtering by status and priority

### In Progress
- [ ] Email notification on task assignment

### Remaining
- [ ] Team management (invite members, manage roles)
- [ ] Export to CSV</code></pre>

<h3>progress.md &mdash; Session-level notes and decisions</h3>
<p>Captures the reasoning behind decisions.</p>

{img("session_files_sidebar.png", "Session Files in VS Code Sidebar")}

<h3>How Claude Accesses Them</h3>
<pre><code>New session. Read the following files in order:
1. CLAUDE.md
2. PRD.md
3. README.md (specifically the Implementation Status section)
4. progress.md

Confirm your understanding of the project state and tell me where we left off.</code></pre>
"""


def ch17():
    return f"""
<h1>Chapter 17: MCP Servers and External Integrations</h1>
{header_img(17)}

<h2>What MCP Enables</h2>
<p>MCP (the <strong>Model Context Protocol</strong>) is Anthropic&rsquo;s open protocol for connecting AI agents to external tools, services, and systems. When an MCP server is connected, Claude Code can act on that service directly.</p>

<h2>Installing an MCP Server</h2>
<ol>
<li>Find the MCP server at github.com/modelcontextprotocol/servers</li>
<li>Install via Claude Code</li>
<li>Provide configuration if required</li>
<li>Restart the session</li>
<li>Verify with <code>/mcp</code></li>
</ol>

{img("mcp_command_list.jpg", "MCP Command List Output")}

<h2>Practical MCP Integrations</h2>
<h3>GitHub (included by default)</h3>
<p>Opens pull requests, reviews PRs, monitors CI/CD, creates issues.</p>
{img("github_mcp_action.png", "GitHub MCP Action Executed")}

<h3>Playwright &mdash; for anything web-based</h3>
<p>Opens a real browser, navigates URLs, completes forms, extracts data.</p>

<h3>Slack, Google Workspace, Notion</h3>
<p>Send messages, read documents, update records &ndash; all via plain English instructions.</p>

<h2>MCP Security Considerations</h2>
<ol>
<li>Grant only the access required</li>
<li>Review before executing</li>
<li>Be specific in your instructions</li>
<li>Do not store credentials in prompts</li>
</ol>
"""


def ch18():
    return f"""
<h1>Chapter 18: Agents, Sub-Agents, and Parallel Workflows</h1>
{header_img(18)}

<h2>Parallel Session Structure</h2>
<p>Multiple Claude Code sessions, each assigned a specific scope, replicate the parallel capacity of a small team. Boris Cherny operates with five or more parallel sessions routinely.</p>

{img("parallel_sessions.png", "Parallel Claude Code Sessions in VS Code")}

<h2>Running Parallel Sessions &mdash; Example</h2>
<p><strong>Window 1 &ndash; Frontend session:</strong></p>
<pre><code>We are building the frontend for the notes application.
Your scope for this session is the client/ directory only.
Do not touch any files in the server/ directory.
Enter Plan Mode first.</code></pre>

<p><strong>Window 2 &ndash; Test suite session:</strong></p>
<pre><code>We are writing integration tests for the notes application REST API.
Your scope is the server/tests/ directory.
Do not modify any files outside server/tests/.</code></pre>

<h2>Sub-Agents</h2>
<p>Claude Code can spawn sub-agents internally &ndash; additional Claude instances dedicated to specific components of a larger task.</p>

<h2>Git Worktrees for Safe Parallel Development</h2>
<pre><code># From the repository root on main
git worktree add ../my-project-auth feature/authentication
git worktree add ../my-project-notifications feature/notifications</code></pre>

<p>Both sessions run against the same repository but in isolated branches. File conflicts are impossible.</p>
"""


def ch19():
    return f"""
<h1>Chapter 19: Skills, Rules, and Persistent Instructions</h1>
{header_img(19)}

<h2>What Persistent Instructions Accomplish</h2>
<p>Without persistent instructions, you re-specify standards in each session. With them, Claude knows the project&rsquo;s conventions from the moment a session begins.</p>

<h2>The CLAUDE.md File</h2>
<pre><code># Project: [Name] &mdash; Claude Context

## Architecture
[Technology stack, infrastructure, auth mechanism, external services]

## Conventions
- [Naming conventions]
- [File organization]
- [Async patterns]
- [Data access patterns]

## Libraries
[What is used, what is prohibited]

## Testing
[Framework, coverage requirements, testing patterns]

## Security
[Specific security requirements]

## Definition of Done
[What constitutes a completed feature]</code></pre>

<h2>Ecosystem-Level Skills</h2>
<p>Organizations are beginning to publish standardized Skills &ndash; pre-written instruction sets that encode best practices for building on their platforms.</p>
"""


def ch20():
    return f"""
<h1>Chapter 20: Autonomous Loops &mdash; Conditions for Use</h1>
{header_img(20)}

<h2>The Structure of a Loop</h2>
<p>In autonomous operation, Claude Code receives a task list and works through it without pausing for approval. The human reviews the aggregate output.</p>

<h2>The Compounding Risk</h2>
<p>A loop amplifies both the quality of its instructions and the defects within them. <strong>Build without loops first.</strong></p>

<h2>Tasks Where Loops Are Appropriate</h2>
<ul>
<li>Adding documentation to a set of functions</li>
<li>Generating tests for components with clear behavior</li>
<li>Applying a defined refactor pattern across files</li>
<li>Running analysis against a set of inputs</li>
</ul>

<h2>Tasks Where Loops Are Not Appropriate</h2>
<ul>
<li>Building new features where scope is not fully defined</li>
<li>Architecture or design work requiring creative decision-making</li>
<li>Any task where acceptability is not specifiable in advance</li>
<li>Work in unfamiliar codebases</li>
</ul>

<h2>Autonomous Loop Example</h2>
<pre><code>You are going to add JSDoc documentation to every function in the utils/ directory.

Rules:
- For each function, add: @description (one line), @param for each parameter,
  and @returns
- Do not change any logic &mdash; only add documentation comments
- Do not modify any files outside of utils/
- Process one file at a time, in alphabetical order
- After completing all files, output a summary

Begin with utils/analyticsHelpers.js and proceed through all files
without stopping for approval.</code></pre>
"""


def ch21():
    return f"""
<h1>Chapter 21: Code Review, Security, and Verification</h1>
{header_img(21)}

<h2>Known Categories of Failure</h2>
<ol>
<li><strong>API hallucination</strong>: Claude may reference functions or library versions that don&rsquo;t exist</li>
<li><strong>Edge case omission</strong>: primary flow correct, boundary conditions unaddressed</li>
<li><strong>Security vulnerability introduction</strong>: SQL injection, inadequate sanitization, insecure credentials</li>
<li><strong>Confident incorrectness</strong>: consistent confidence regardless of accuracy</li>
</ol>

<h2>The Verification Standard</h2>
<ol>
<li><strong>Read the code</strong> &ndash; understand what each significant section does</li>
<li><strong>Test the behavior</strong> &ndash; manually exercise the functionality</li>
<li><strong>Use automated verification</strong> &ndash; request Claude generate tests</li>
<li><strong>Apply heightened scrutiny to sensitive domains</strong></li>
</ol>

<h2>The Continued Role of Writing Code</h2>
<p>Developers who write some code themselves maintain significantly better understanding of their systems. Use Claude Code to eliminate mechanical overhead. Don&rsquo;t use it to replace engagement with the system you are building.</p>
"""


def ch22():
    return f"""
<h1>Chapter 22: Starter Project Blueprints</h1>
{header_img(22)}

<p>Six project blueprints, each designed for a specific stage of competency:</p>

<h2>Blueprint 1: Personal Homepage</h2>
<p><strong>For:</strong> Absolute beginners. <strong>Tech:</strong> HTML5, CSS3.</p>

<h2>Blueprint 2: Task Manager with localStorage</h2>
<p><strong>For:</strong> Early intermediate. <strong>Tech:</strong> HTML5, CSS3, vanilla JavaScript.</p>

<h2>Blueprint 3: API-Connected Data Dashboard</h2>
<p><strong>For:</strong> Intermediate. <strong>Tech:</strong> HTML5, CSS3, vanilla JavaScript + Open-Meteo API.</p>

<h2>Blueprint 4: Full-Stack Notes Application</h2>
<p><strong>For:</strong> Intermediate-advanced. <strong>Tech:</strong> Node.js, Express, SQLite, vanilla JS frontend.</p>

<h2>Blueprint 5: CLI Automation Tool</h2>
<p><strong>For:</strong> Developers with CLI comfort. <strong>Tech:</strong> Node.js, commander, fs-extra.</p>

<h2>Blueprint 6: Internal Team Tool</h2>
<p><strong>For:</strong> Advanced intermediate. <strong>Tech:</strong> Node.js, Express, SQLite, vanilla JS.</p>

<h2>Progression Through the Blueprints</h2>
<table>
<tr><th>Blueprint</th><th>Key Pattern Introduced</th></tr>
<tr><td>1. Homepage</td><td>File structure, static HTML/CSS</td></tr>
<tr><td>2. Task Manager</td><td>JavaScript state, localStorage, component separation</td></tr>
<tr><td>3. API Dashboard</td><td>External API, async/await, loading and error states</td></tr>
<tr><td>4. Notes App</td><td>Backend + frontend, REST, database CRUD</td></tr>
<tr><td>5. CLI Tool</td><td>Command-line interfaces, templating, file system automation</td></tr>
<tr><td>6. Team Tool</td><td>Multi-user, validation layers, production-readiness</td></tr>
</table>
"""


def ch23():
    return f"""
<h1>Chapter 23: The Current Frontier of Claude Code</h1>
{header_img(23)}

<h2>Proactive Task Generation</h2>
<p>Claude Code is beginning to generate actionable suggestions based on observed project signals &ndash; reading Slack feedback, examining GitHub issues, reviewing telemetry data, and surfacing suggestions with associated pull requests.</p>

<h2>Beyond Software Development</h2>
<p>Boris&rsquo;s assessment: &ldquo;Coding is largely solved &ndash; at least the kind of coding I do.&rdquo; The frontier is expanding into adjacent domains: user research synthesis, product specification, market analysis, customer communication, project coordination.</p>

<h2>Build for the Model Six Months Ahead</h2>
<blockquote>&ldquo;Build for the model six months from now, not for the model of today.&rdquo; &mdash; Boris Cherny</blockquote>
"""


def ch24():
    return f"""
<h1>Chapter 24: Software Engineering as a Discipline</h1>
{header_img(24)}

<h2>Three Levels of Engagement with Software</h2>
<ol>
<li><strong>Programming</strong>: the translation of logic into code &ndash; the mechanical layer</li>
<li><strong>Software engineering</strong>: design and construction of reliable, maintainable systems</li>
<li><strong>Software architecture</strong>: making structural decisions that determine what a system can become</li>
</ol>

<p>Claude Code handles a significant portion of the programming layer. The engineering and architecture layers remain human responsibilities.</p>

<h2>What Remains Essential to Learn</h2>
<h3>How systems work</h3>
<p>Understanding why a query index matters, what a foreign key constraint enforces, how a session token is validated. You don&rsquo;t need to implement these by hand. You need to understand them.</p>

<h3>Why design decisions exist</h3>
<p>Separation of concerns, dependency inversion, input validation, layered access control are solutions to recurring engineering problems.</p>

<h3>What quality looks like</h3>
<p>Readable code. Consistent behavior. Graceful error handling. Clear interfaces. Adequate test coverage.</p>

<h2>Originality Over Imitation</h2>
<p>The barrier to building novel software has changed. The question worth asking is not &ldquo;what already exists that I could rebuild?&rdquo; but &ldquo;what should exist that does not?&rdquo;</p>
"""


def ch25():
    return f"""
<h1>Chapter 25: A Structured Path Forward</h1>
{header_img(25)}

<h2>Beginning This Week</h2>
<ul>
<li><strong>Day 1:</strong> Install VS Code and the Claude Code extension. Configure your account.</li>
<li><strong>Day 2:</strong> Define your first project. Write down five specific features.</li>
<li><strong>Day 3:</strong> Use Plan Mode to discuss the project with Claude. Implement Feature 1.</li>
<li><strong>Day 4:</strong> Test Feature 1. Implement Feature 2.</li>
<li><strong>Day 5:</strong> Refine the project. Ask Claude to review it against the original specification.</li>
<li><strong>Day 6:</strong> Share the project with someone for honest feedback.</li>
<li><strong>Day 7:</strong> Assess the week. What would you do differently?</li>
</ul>

<h2>The Development Sequence</h2>
<ul>
<li><strong>Stage 1 &ndash; Orientation (Weeks 1&ndash;4):</strong> Web-based projects. Single-feature scope.</li>
<li><strong>Stage 2 &ndash; Construction (Months 1&ndash;3):</strong> Multi-feature projects. Databases, APIs, multi-file architecture.</li>
<li><strong>Stage 3 &ndash; Professional Practice (Months 3&ndash;6):</strong> Full-stack. Deployment. MCP integrations.</li>
<li><strong>Stage 4 &ndash; Advanced Operation (Months 6+):</strong> Parallel agents. Autonomous loops. Custom Skills.</li>
</ul>

<h2>Principles for Continued Growth</h2>
<ul>
<li>Analyze every unexpected output</li>
<li>Read and understand the code Claude writes</li>
<li>Study software that you consider excellent</li>
<li>Write some code yourself</li>
</ul>
"""


def appendices():
    return """
<h1>Appendix A: Claude Code Command Reference</h1>

<table>
<tr><th>Command</th><th>Function</th></tr>
<tr><td><code>/help</code></td><td>Display all available commands</td></tr>
<tr><td><code>/model</code></td><td>Select active model (Sonnet, Opus, Haiku)</td></tr>
<tr><td><code>/permissions</code></td><td>Review and modify permissions</td></tr>
<tr><td><code>/clear</code></td><td>Reset the current session context</td></tr>
<tr><td>Shift+Tab (&times;2)</td><td>Activate Plan Mode (terminal)</td></tr>
<tr><td>Ctrl+C</td><td>Interrupt the current operation</td></tr>
<tr><td>@filename</td><td>Reference a specific file in a prompt</td></tr>
<tr><td><code>/mcp</code></td><td>Manage connected MCP servers</td></tr>
</table>

<h1>Appendix B: Standard Prompt Templates</h1>

<h2>Beginning a new feature</h2>
<pre><code>I want to implement the following feature:

[Feature title]
[Behavioral specification from PRD]

Enter Plan Mode and show me your proposed approach before writing any code.
Include: files to be affected, implementation sequence, data flow, edge cases.</code></pre>

<h2>Diagnosing a defect</h2>
<pre><code>A defect exists with the following characteristics:

Expected behavior: [description]
Observed behavior: [description]
Steps to reproduce: [sequence]
Relevant files: [if known]

Diagnose the cause and propose a correction. Do not implement until I have
reviewed your diagnosis.</code></pre>

<h2>Code review</h2>
<pre><code>Review the implementation you produced for [feature] against the following criteria:

1. Are there edge cases not handled?
2. Are there security considerations that require attention?
3. Is the code readable and maintainable?
4. Is error handling adequate?

Provide your assessment before I approve this feature as complete.</code></pre>

<h2>Context loading for a new session</h2>
<pre><code>New session. Begin by reading the following files in order:
1. PRD.md
2. CLAUDE.md
3. README.md

Confirm your understanding of the project's current state and identify
where we left off.</code></pre>

<h1>Appendix C: Reference Material</h1>

<h2>Anthropic Documentation</h2>
<ul>
<li>claude.ai &mdash; Account management and Claude.ai access</li>
<li>code.claude.ai &mdash; Claude Code installation and official documentation</li>
</ul>

<h2>Foundational Reading</h2>
<ul>
<li><em>The Bitter Lesson</em> &mdash; Rich Sutton</li>
<li><em>A Philosophy of Software Design</em> &mdash; John Ousterhout</li>
<li><em>Fundamentals of Software Architecture</em> &mdash; Mark Richards and Neal Ford</li>
</ul>

<h2>For Those New to Web Development</h2>
<ul>
<li>The Odin Project &mdash; free, project-based curriculum</li>
<li>freeCodeCamp &mdash; free, structured curriculum</li>
</ul>
"""


def closing():
    return """
<h1>Closing</h1>

<p>This handbook was written in February 2026. The specifics of Claude Code will continue to evolve. Some of what is written here will require updating within months.</p>

<p>The underlying principles will not.</p>

<p>The quality of what you build with Claude Code is determined by the quality of your planning, the precision of your communication, the rigor of your verification, and the clarity of your standards. These are properties of practice, not of tooling. They compound. They do not expire.</p>

<p style="text-align:center; margin-top:2em;"><em>Source: <a href="https://www.freecodecamp.org/news/claude-code-handbook/">freeCodeCamp &mdash; The Claude Code Handbook</a></em></p>
"""


# ---------------------------------------------------------------------------
# EPUB builder
# ---------------------------------------------------------------------------

def build_epub():
    book = epub.EpubBook()
    uid = str(uuid.uuid4())
    book.set_identifier(uid)
    book.set_title("The Claude Code Handbook")
    book.set_language("en")
    book.add_author("Vahe Aslanyan")
    book.add_metadata("DC", "description",
                       "A Professional Introduction to Building with AI-Assisted Development")
    book.add_metadata("DC", "publisher", "freeCodeCamp")
    book.add_metadata("DC", "date", "2026-03")

    # --- Add cover image ---
    cover_path = IMAGES_DIR / "cover.png"
    if cover_path.exists():
        book.set_cover("cover.png", cover_path.read_bytes())

    # --- Add all images ---
    epub_images = []
    for fname, _ in IMAGE_CATALOG:
        fpath = IMAGES_DIR / fname
        if not fpath.exists():
            continue
        ext = fname.rsplit(".", 1)[-1].lower()
        media_map = {
            "png": "image/png",
            "jpg": "image/jpeg",
            "jpeg": "image/jpeg",
            "gif": "image/gif",
            "svg": "image/svg+xml",
            "webp": "image/webp",
        }
        media_type = media_map.get(ext, "image/png")
        ei = epub.EpubImage()
        ei.file_name = f"images/{fname}"
        ei.media_type = media_type
        ei.content = fpath.read_bytes()
        book.add_item(ei)
        epub_images.append(ei)

    # --- Add stylesheet ---
    style = epub.EpubItem(
        uid="style",
        file_name="style/book.css",
        media_type="text/css",
        content=STYLESHEET.encode("utf-8"),
    )
    book.add_item(style)

    # --- Chapter definitions ---
    chapters_data = [
        ("title",      "Title Page",                                           title_page),
        ("preface",    "Preface",                                              preface),
        ("ch01",       "Chapter 1: The Context That Made Claude Code Necessary", ch01),
        ("ch02",       "Chapter 2: Anthropic — Background and Purpose",        ch02),
        ("ch03",       "Chapter 3: The Claude Model Family",                   ch03),
        ("ch04",       "Chapter 4: What Claude Code Is",                       ch04),
        ("ch05",       "Chapter 5: Why the Development Community Required This", ch05),
        ("ch06",       "Chapter 6: Installation and Initial Setup",            ch06),
        ("ch07",       "Chapter 7: VS Code and the Claude Code Extension",     ch07),
        ("ch08",       "Chapter 8: Subscriptions, Token Costs, and Usage",     ch08),
        ("ch09",       "Chapter 9: Working in Your First Session",             ch09),
        ("ch10",       "Chapter 10: Prompt Discipline — Inputs Determine Outputs", ch10),
        ("ch11",       "Chapter 11: Planning as a Core Practice",              ch11),
        ("ch12",       "Chapter 12: Building Feature by Feature",              ch12),
        ("ch13",       "Chapter 13: How Claude Code Actually Works",           ch13),
        ("ch14",       "Chapter 14: Architecting Applications Well with Claude Code", ch14),
        ("ch15",       "Chapter 15: Plan Mode, Edit Mode, and Operational Modes", ch15),
        ("ch16",       "Chapter 16: Context Windows and Session Management",   ch16),
        ("ch17",       "Chapter 17: MCP Servers and External Integrations",    ch17),
        ("ch18",       "Chapter 18: Agents, Sub-Agents, and Parallel Workflows", ch18),
        ("ch19",       "Chapter 19: Skills, Rules, and Persistent Instructions", ch19),
        ("ch20",       "Chapter 20: Autonomous Loops — Conditions for Use",    ch20),
        ("ch21",       "Chapter 21: Code Review, Security, and Verification",  ch21),
        ("ch22",       "Chapter 22: Starter Project Blueprints",               ch22),
        ("ch23",       "Chapter 23: The Current Frontier of Claude Code",      ch23),
        ("ch24",       "Chapter 24: Software Engineering as a Discipline",     ch24),
        ("ch25",       "Chapter 25: A Structured Path Forward",                ch25),
        ("appendices", "Appendices",                                           appendices),
        ("closing",    "Closing",                                              closing),
    ]

    epub_chapters = []
    for cid, ctitle, cfunc in chapters_data:
        html_body = cfunc().strip()
        c = epub.EpubHtml(
            title=ctitle,
            file_name=f"{cid}.xhtml",
            lang="en",
        )
        c.set_content(f"<html><head></head><body>{html_body}</body></html>")
        c.add_item(style)
        book.add_item(c)
        epub_chapters.append(c)

    # --- Table of contents ---
    book.toc = [
        epub.Link(f"{cid}.xhtml", ctitle, cid)
        for cid, ctitle, _ in chapters_data
    ]

    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    # --- Spine ---
    book.spine = ["nav"] + epub_chapters

    # --- Write ---
    out_path = WORKSPACE / "The_Claude_Code_Handbook.epub"
    epub.write_epub(str(out_path), book)
    return out_path


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    print("=" * 60)
    print("The Claude Code Handbook — EPUB Generator")
    print("=" * 60)

    print("\n[1/2] Downloading images...")
    download_images()

    print("\n[2/2] Building EPUB...")
    out = build_epub()
    print(f"\nDone! EPUB written to:\n  {out}")
    print(f"  File size: {out.stat().st_size / 1024:.0f} KB")
