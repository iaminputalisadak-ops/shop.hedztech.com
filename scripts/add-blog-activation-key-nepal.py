"""Add the 'activation key in Nepal' pillar blog post to the static blog JSON files (idempotent)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = [
    ROOT / "frontend" / "public" / "blog-posts.json",
    ROOT / "frontend" / "dist" / "blog-posts.json",
    ROOT / "frontend" / "dist" / "assets" / "blog-posts.json",
]

SLUG = "activation-key-in-nepal-windows-office-buying-guide"
IMG = "/uploads/activation-key-nepal-windows-office-activated.jpg"
ALT = ("Person typing on a laptop in a Kathmandu home office with the Windows-style Activation settings page "
       "showing a green Activated checkmark, beside a license key card")

FAQ = [
    {"q": "What is an activation key in Nepal and how is it different from a product key?",
     "a": "In everyday use the two terms mean the same thing: a 25-character code (for example XXXXX-XXXXX-XXXXX-XXXXX-XXXXX) that links your copy of Windows or Office to a valid license. Sellers in Nepal use both words. What matters is the license type behind the key: Retail, OEM or Volume."},
    {"q": "Where can I buy a genuine Windows or Office activation key in Nepal?",
     "a": "Buy from a seller that shows clear license types, gives an order record, delivers by email or WhatsApp, and offers support if activation fails. Nepal TechGuard sells genuine Windows, Office and antivirus keys with instant delivery in Nepal."},
    {"q": "Why is a very cheap activation key risky?",
     "a": "Prices far below the market often mean a reused, region-blocked or volume (KMS) key. These can activate today and be blocked later, leaving you with a watermark or a locked Office install."},
    {"q": "Can I use my activation key on a new PC?",
     "a": "Retail keys can usually be moved to a new PC after you remove them from the old one. OEM keys are tied to the first motherboard they activate on, so a new PC normally needs a new license."},
    {"q": "How do I check if Windows is activated?",
     "a": "Open Settings, then System, then Activation. It should say Activated. For more detail, run slmgr /xpr in an elevated Command Prompt to see whether activation is permanent."},
    {"q": "What should I do if my activation key shows an error?",
     "a": "Check that the edition matches the key (Pro key on a Pro install), confirm you are online, and note the error code such as 0xC004F050. If the key came from a trusted seller, contact their support with your order details."},
]

HTML = f"""
<p>If you searched for an <strong>activation key in Nepal</strong>, you probably want one thing: a Windows or Microsoft Office key that works, stays working and does not cost more than it should. The market is full of confusing offers, so this guide explains what an activation key is, which types exist, how to spot a risky listing, how to activate step by step, and where to buy safely.</p>

<figure>
<img src="{IMG}" alt="{ALT}" width="1280" height="720" loading="lazy" style="width:100%;height:auto;border-radius:12px" />
<figcaption>A genuine key should end with a clear "Activated" status in your settings.</figcaption>
</figure>

<h2>What is an activation key?</h2>
<p>An activation key (also called a product key or license key) is a 25-character code that proves your copy of Windows or Office is licensed. When you enter it, the software contacts Microsoft's servers and the license is attached to your device or, for Microsoft 365, to your account. In Nepal, shops use "activation key", "product key" and "license key" interchangeably. The important question is not the name but the <em>license type</em> behind the code.</p>

<h2>Types of activation keys you will see in Nepal</h2>
<ul>
<li><strong>Retail:</strong> sold to end users. It can usually be transferred to another PC after you remove it from the old one. This is the safest choice for most people.</li>
<li><strong>OEM:</strong> tied to the first motherboard it activates on. Cheaper, but a board change often means a new license.</li>
<li><strong>Volume (MAK/KMS):</strong> meant for organisations with many PCs. KMS keys need periodic renewal, so they are a red flag on a personal computer.</li>
<li><strong>Digital license:</strong> no visible key. Many branded laptops activate this way automatically.</li>
<li><strong>Subscription (Microsoft 365):</strong> tied to a Microsoft account and renewed yearly, not a one-time key.</li>
</ul>
<p>For a deeper comparison, read our guide on <a href="/blog/windows-11-pro-key-nepal-retail-vs-oem">Retail vs OEM Windows 11 Pro keys</a> and the <a href="/blog/software-licensing-oem-retail-volume-explained">OEM, Retail and Volume licensing explainer</a>.</p>

<h2>How much does an activation key cost in Nepal?</h2>
<p>Prices change with the product, the license type and the exchange rate, so no honest guide can give one fixed number. These factors move the price most:</p>
<ul>
<li>Windows Home vs Pro vs Enterprise, and Office 2024 vs 2021 vs Microsoft 365.</li>
<li>Retail vs OEM vs volume license.</li>
<li>Number of PCs covered by the key.</li>
<li>Whether support and installation help are included.</li>
</ul>
<p>Check current Nepali rupee prices in our <a href="/category/windows">Windows license keys</a>, <a href="/category/office-2024">Office 2024</a> and <a href="/category/microsoft-365-office-365">Microsoft 365</a> categories, or read the <a href="/blog/windows-11-pro-key-price-nepal">Windows 11 Pro key price guide</a> and the <a href="/blog/microsoft-office-price-nepal-buying-guide">Microsoft Office price guide</a>.</p>

<h2>6 warning signs of a fake or risky activation key</h2>
<ol>
<li><strong>Price far below the market.</strong> A deal that looks too good usually is.</li>
<li><strong>No license type stated.</strong> A seller who cannot say Retail, OEM or Volume is hiding something.</li>
<li><strong>No order record or invoice.</strong> You need proof if activation fails later.</li>
<li><strong>Asks you to disable antivirus or run an "activator".</strong> Activators are cracks, not licenses, and often carry malware.</li>
<li><strong>"Lifetime" promises with no support.</strong> A genuine seller stands behind the key.</li>
<li><strong>One key shared with many buyers.</strong> Shared keys get blocked.</li>
</ol>
<p>You can check a key you were given using our guide to <a href="/blog/check-genuine-windows-office-license">checking a genuine Windows or Office license</a>.</p>

<h2>How to activate Windows with your key</h2>
<ol>
<li>Install the same edition you bought (Windows 11 Pro key on a Pro install).</li>
<li>Connect to the internet.</li>
<li>Open <strong>Settings → System → Activation</strong>.</li>
<li>Select <strong>Change product key</strong> and enter the 25-character code.</li>
<li>Wait for the message that Windows is activated.</li>
<li>Optional: run <code>slmgr /xpr</code> in an elevated Command Prompt to confirm the activation is permanent.</li>
</ol>

<h2>How to activate Microsoft Office</h2>
<ol>
<li>Open Word or Excel and choose <strong>Account</strong>, or go to the Microsoft redeem page and sign in with your Microsoft account.</li>
<li>Enter the key and follow the prompts to download and install.</li>
<li>Open Word, go to <strong>Account → Product Information</strong>, and confirm it shows a licensed product.</li>
</ol>
<p>Lost your key after a reinstall? See how to <a href="/blog/recover-lost-windows-office-product-key">recover a lost Windows or Office product key</a>.</p>

<h2>Common activation errors and quick fixes</h2>
<ul>
<li><code>0xC004F050</code>: invalid key or wrong edition. Match the key to the installed edition.</li>
<li><code>0xC004C003</code>: the key is blocked. Contact your seller with your order details.</li>
<li><code>0xC004F034</code>: validation failed or no connection. Check the internet and retry.</li>
<li><strong>"Activate Windows" watermark after a hardware change:</strong> run the Activation troubleshooter and sign in with the Microsoft account linked to your license.</li>
</ul>
<p>Our <a href="/blog/windows-11-activation-troubleshooting-guide">Windows 11 activation troubleshooting guide</a> goes deeper on each error.</p>

<h2>Where to buy an activation key in Nepal safely</h2>
<p>A trustworthy seller should offer clear license types, instant digital delivery, local payment options, an order record and real support. Browse genuine <a href="/category/windows">Windows keys</a>, <a href="/category/office-2021">Office keys</a> and <a href="/category/antivirus-security">antivirus licenses</a> at Nepal TechGuard, and use the <a href="/category/installation-services">installation services</a> if you want help setting up. Our <a href="/blog/buy-software-online-safely-nepal">guide to buying software online safely in Nepal</a> lists the checks to make before you pay.</p>

<h2>Need a new PC or business IT support?</h2>
<p>A genuine key is only half the setup. If you are still choosing hardware, <a href="https://pcwnepal.com.np" target="_blank" rel="noopener">PCW Nepal</a> lists laptops, desktops and computer accessories you can compare before buying. For companies that need systems planned and rolled out across several PCs, <a href="https://hedztech.com" target="_blank" rel="noopener">Hedztech Private Limited</a> is a Nepal-based technology company that works on software, websites and business automation. Pair either with our <a href="/blog/new-pc-setup-nepal-genuine-windows-office-antivirus-checklist">new PC setup checklist</a> to get a licensed machine running the right way.</p>

<h2>Frequently asked questions</h2>
{"".join(f"<h3>{f['q']}</h3><p>{f['a']}</p>" for f in FAQ)}

<h2>Final word</h2>
<p>The best activation key in Nepal is not the cheapest one. It is a Retail or clearly labeled license from a seller with an order record and support. Confirm the edition, activate, check the status, and keep your order email safe. Do that and your Windows and Office will stay activated for years.</p>
""".strip()

POST = {
    "slug": SLUG,
    "title": "Activation Key in Nepal: Windows & Office Buying Guide 2026",
    "description": ("Activation key in Nepal explained: Retail vs OEM, price factors, fake-key warning signs, "
                    "step-by-step Windows and Office activation, and where to buy safely."),
    "cover": IMG,
    "image": IMG,
    "coverAlt": ALT,
    "publishedAt": "2026-12-07",
    "tags": ["Activation Key", "Windows", "Office", "Buying Guide"],
    "faq": FAQ,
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
print("title", len(POST["title"]), "desc", len(POST["description"]))
