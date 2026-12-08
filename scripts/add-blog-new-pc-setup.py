"""Add the 'new PC setup in Nepal' blog post to the static blog JSON files (idempotent)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = [
    ROOT / "frontend" / "public" / "blog-posts.json",
    ROOT / "frontend" / "dist" / "blog-posts.json",
    ROOT / "frontend" / "dist" / "assets" / "blog-posts.json",
]

SLUG = "new-pc-setup-nepal-genuine-windows-office-antivirus-checklist"
IMG = "/uploads/new-pc-setup-nepal-genuine-software-checklist.jpg"
ALT = ("New silver laptop on a wooden office desk in Kathmandu showing a security shield on screen, "
       "next to a notebook with a setup checklist")

HTML = f"""
<p>Buying a new laptop or desktop is the easy part. Turning it into a safe, properly licensed work machine is where most people in Nepal lose time and money: an unactivated Windows watermark, an Office trial that expires in a month, or free antivirus that slows everything down. This <strong>new PC setup checklist for Nepal</strong> walks you through the order that works, from choosing the hardware to activating genuine software.</p>

<figure>
<img src="{IMG}" alt="{ALT}" width="1280" height="720" loading="lazy" style="width:100%;height:auto;border-radius:12px" />
<figcaption>A short checklist before you install anything saves hours of rework later.</figcaption>
</figure>

<h2>Step 1: Buy the right hardware first</h2>
<p>Decide what the machine will actually do. A student writing assignments needs a very different laptop from an accountant running large spreadsheets or a designer rendering video. Match RAM (8 GB minimum, 16 GB if you multitask), an SSD (not a hard disk) and a recent processor to your real workload.</p>
<p>If you are still choosing a machine, <a href="https://pcwnepal.com.np" target="_blank" rel="noopener">PCW Nepal</a> lists laptops, desktops and computer accessories, so you can compare options before you spend. Ask for the invoice and warranty card, and keep both. You will need the invoice for warranty claims and for any business software purchase.</p>

<h2>Step 2: Check what Windows came with the PC</h2>
<p>Many branded laptops ship with Windows already activated through a digital license. Open <strong>Settings → System → Activation</strong> and confirm it says <em>Activated</em>. If you built your own PC or bought a machine with no operating system, you need a license before you install.</p>
<p>Choose the edition carefully. Windows 11 Home is fine for personal use. Windows 11 Pro adds BitLocker disk encryption, Remote Desktop host and domain join, which most offices need. Our guide to <a href="/blog/windows-11-pro-key-nepal-retail-vs-oem">Retail vs OEM Windows 11 Pro keys</a> explains which license type survives a motherboard change, and you can browse <a href="/category/windows">genuine Windows license keys in Nepal</a> when you are ready to buy.</p>

<h2>Step 3: Install Windows, then run updates before anything else</h2>
<ol>
<li>Install the same edition you purchased (Pro key on a Pro install).</li>
<li>Connect to the internet and run <strong>Windows Update</strong> until it reports nothing pending.</li>
<li>Install the manufacturer drivers for graphics, Wi-Fi and chipset.</li>
<li>Sign in with a Microsoft account so your digital license is linked for future reinstalls.</li>
</ol>
<p>Updating before you install other software means fewer driver conflicts and closes known security holes from day one.</p>

<h2>Step 4: Pick Microsoft Office the way you actually work</h2>
<p>There is no single best Office option. The right choice depends on how long you will keep the PC and how many devices you use:</p>
<ul>
<li><strong>One PC, long term:</strong> a one-time license such as <a href="/category/office-2024">Office 2024</a> is usually the lowest total cost.</li>
<li><strong>Several devices and cloud storage:</strong> a <a href="/category/microsoft-365-office-365">Microsoft 365 subscription</a> includes OneDrive and runs on more than one device.</li>
<li><strong>Older hardware:</strong> <a href="/category/office-2021">Office 2021</a> still runs well on modest machines.</li>
</ul>
<p>Not sure which fits? Read <a href="/blog/office-2024-vs-microsoft-365-nepal">Office 2024 vs Microsoft 365 for Nepal</a> for a side-by-side comparison.</p>

<h2>Step 5: Protect the PC with real antivirus</h2>
<p>Windows Security is a decent baseline, but a business PC that handles customer data, online banking or client files deserves a paid suite with ransomware protection and web filtering. Compare options in <a href="/category/antivirus-security">antivirus and security software</a>, and follow the <a href="/blog/antivirus-installation-guide-beginners">antivirus installation guide for beginners</a> so you do not end up with two security products fighting each other.</p>

<h2>Step 6: Back up and verify your licenses</h2>
<ul>
<li>Save every license key and order email in a password manager or a secure folder.</li>
<li>Turn on File History or OneDrive backup for Documents and Desktop.</li>
<li>Run <code>slmgr /xpr</code> in an elevated Command Prompt to confirm Windows shows a permanent activation.</li>
<li>Open Word, then <strong>Account → Product Information</strong>, to confirm Office is licensed.</li>
</ul>
<p>If you ever need to check a key you were given, our guide to <a href="/blog/check-genuine-windows-office-license">checking a genuine Windows or Office license</a> shows what to look for.</p>

<h2>When to ask for professional IT help</h2>
<p>For one personal laptop, the steps above take an afternoon. For an office with several PCs, a shared printer, email, backups and user accounts, it is worth getting help. <a href="https://hedztech.com" target="_blank" rel="noopener">Hedztech Private Limited</a> is a Nepal-based technology company that works on software, websites and business automation. If you need a team to plan and roll out systems for your business, you can contact them directly. You can also ask our team about <a href="/category/installation-services">installation services</a> if you want a licensed copy of Windows or Office installed for you.</p>

<h2>Quick answers</h2>
<h3>Do I need to buy Windows if my laptop came with it?</h3>
<p>Usually not. If Settings shows Windows as activated with a digital license, you are covered. Only buy a key if the PC shipped without an operating system or if you upgrade the edition, for example Home to Pro.</p>
<h3>Is a very cheap Windows key safe?</h3>
<p>Be careful. Prices far below the market often point to a volume or reused key that can be blocked later. Buy from a seller that gives an order record and support if activation fails.</p>
<h3>Should I install Office or use the free web version?</h3>
<p>The free web apps work for light editing. If you work offline, use advanced Excel features, or share files with clients, a desktop Office license is worth it.</p>

<h2>Final checklist</h2>
<p>Buy hardware that fits your work, confirm Windows activation, update everything, choose Office by usage, add antivirus, and back up your keys. Do that in order and your new PC will be fast, safe and fully licensed from day one. Browse the full <a href="/">Nepal TechGuard store</a> to get genuine Windows, Office and antivirus with instant delivery.</p>
""".strip()

POST = {
    "slug": SLUG,
    "title": "New PC Setup in Nepal: Windows, Office & Antivirus Checklist",
    "description": ("Setting up a new PC in Nepal? Follow this step-by-step checklist for genuine Windows, "
                    "Office and antivirus, plus where to buy hardware and get IT help."),
    "cover": IMG,
    "image": IMG,
    "coverAlt": ALT,
    "publishedAt": "2026-12-06",
    "tags": ["Setup Guide", "Windows", "Office", "Antivirus"],
    "html": HTML,
}

for path in TARGETS:
    if not path.parent.exists():
        continue
    data = json.loads(path.read_text(encoding="utf-8")) if path.exists() else []
    data = [p for p in data if p.get("slug") != SLUG]
    data.insert(0, POST)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    print("updated", path, len(data))
