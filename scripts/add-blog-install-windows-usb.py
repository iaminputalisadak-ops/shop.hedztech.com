"""Add the 'install Windows 11 from USB in Nepal' blog post to the static blog JSON files (idempotent)."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TARGETS = [
    ROOT / "frontend" / "public" / "blog-posts.json",
    ROOT / "frontend" / "dist" / "blog-posts.json",
    ROOT / "frontend" / "dist" / "assets" / "blog-posts.json",
]

SLUG = "how-to-install-windows-11-from-usb-nepal-step-by-step"
IMG = "/uploads/install-windows-11-usb-nepal-guide.jpg"
ALT = ("USB flash drive plugged into a laptop on a wooden desk in Kathmandu while the screen shows an "
       "operating system setup wizard, with a notebook listing backup, update, install and restart steps")

FAQ = [
    {"q": "What size USB drive do I need to install Windows 11?",
     "a": "An 8 GB USB drive is the minimum, but 16 GB is more comfortable. The drive will be erased when you create the installer, so use an empty one or copy your files off first."},
    {"q": "Will installing Windows 11 from USB delete my files?",
     "a": "A clean install on the system drive erases everything on it, including Documents and Desktop. Back up first. Choosing Upgrade from inside Windows keeps your files, but a clean install is better for slow or corrupted PCs."},
    {"q": "Do I need a product key during installation?",
     "a": "You can choose I don't have a product key and activate later. If the PC previously had a digital license, Windows usually activates itself once you are online. Otherwise enter your key under Settings, System, Activation."},
    {"q": "My PC says it cannot run Windows 11. What does that mean?",
     "a": "Windows 11 officially needs a compatible 64-bit processor, 4 GB RAM, 64 GB storage, UEFI with Secure Boot and TPM 2.0. Check Secure Boot and TPM in your BIOS first, as they are sometimes just switched off."},
    {"q": "Which key opens the boot menu on my laptop?",
     "a": "It depends on the brand. Common keys are F12 (Dell, Lenovo, Acer), Esc or F9 (HP), and F2 or Esc (Asus). Press it repeatedly right after you power on."},
    {"q": "Where can I get help if installation fails?",
     "a": "Note the error message, make sure the edition matches your key, and try a different USB port or a freshly made installer. If it still fails, ask a professional or use an installation service."},
]

HTML = f"""
<p>Knowing how to <strong>install Windows 11 from a USB drive</strong> is one of the most useful skills for anyone in Nepal who owns a laptop or builds their own PC. It lets you refresh a slow machine, set up a PC that came with no operating system, or recover after a crash. This guide walks through every step, from checking requirements to the first boot.</p>

<figure>
<img src="{IMG}" alt="{ALT}" width="1280" height="720" loading="lazy" style="width:100%;height:auto;border-radius:12px" />
<figcaption>A prepared USB installer and a short checklist make the job simple.</figcaption>
</figure>

<h2>Before you start: what you need</h2>
<ul>
<li>A USB drive of at least 8 GB (16 GB recommended). It will be erased.</li>
<li>A working PC with internet access to create the installer.</li>
<li>Your Windows license key, or the Microsoft account linked to your digital license.</li>
<li>A backup of your files on an external drive or cloud storage.</li>
<li>The power adapter connected, especially on a laptop.</li>
</ul>
<p>If you need a spare USB drive or other computer accessories, <a href="https://pcwnepal.com.np" target="_blank" rel="noopener">PCW Nepal</a> lists laptops, desktops and accessories you can compare before buying.</p>

<h2>Step 1: Check Windows 11 system requirements</h2>
<p>Microsoft lists these minimums for Windows 11:</p>
<ul>
<li>A compatible 64-bit processor with 2 or more cores at 1 GHz or faster.</li>
<li>4 GB of RAM or more.</li>
<li>64 GB of storage or more.</li>
<li>UEFI firmware with Secure Boot capability.</li>
<li>TPM version 2.0.</li>
</ul>
<p>On many PCs, Secure Boot and TPM exist but are turned off in the BIOS. Enable them there before you give up on an older machine. If the hardware truly cannot run Windows 11, read our <a href="/blog/windows-11-vs-windows-10-upgrade-2026">Windows 11 vs Windows 10 upgrade guide</a>.</p>

<h2>Step 2: Back up your data</h2>
<p>A clean install wipes the system drive. Copy Documents, Desktop, Downloads, browser bookmarks and any work files to an external drive or cloud storage. Also note your installed software and save your license keys. If you lost a key, see how to <a href="/blog/recover-lost-windows-office-product-key">recover a lost Windows or Office product key</a>.</p>

<h2>Step 3: Create the Windows 11 installer USB</h2>
<ol>
<li>On a working PC, download the official <strong>Windows 11 Media Creation Tool</strong> from Microsoft's website.</li>
<li>Run it, accept the terms and choose the language and edition.</li>
<li>Select <strong>USB flash drive</strong> and pick your drive.</li>
<li>Wait for the download and creation to finish. This can take 20 to 60 minutes depending on your internet speed.</li>
</ol>
<p>Always download from Microsoft directly. Modified or "pre-activated" images from random sites are a common source of malware.</p>

<h2>Step 4: Boot the PC from the USB drive</h2>
<ol>
<li>Plug the USB drive into the target PC and power it on.</li>
<li>Repeatedly press the boot menu key. Common keys are F12 (Dell, Lenovo, Acer), Esc or F9 (HP), and F2 or Esc (Asus).</li>
<li>Choose the USB device, usually labeled UEFI.</li>
<li>When prompted, press any key to boot from the drive.</li>
</ol>

<h2>Step 5: Install Windows 11</h2>
<ol>
<li>Choose your language, time and keyboard, then click <strong>Install now</strong>.</li>
<li>Enter your key, or choose <strong>I don't have a product key</strong> to activate later.</li>
<li>Select the edition that matches your license (Home or Pro).</li>
<li>Choose <strong>Custom: Install Windows only</strong>.</li>
<li>Select the drive to install on. Delete old partitions only if you are sure the data is backed up.</li>
<li>Click Next and wait. The PC will restart several times. Remove the USB drive when it first reboots into setup.</li>
</ol>

<h2>Step 6: First-time setup and activation</h2>
<ol>
<li>Choose your region and keyboard layout, then sign in with a Microsoft account.</li>
<li>Run <strong>Windows Update</strong> until nothing is pending.</li>
<li>Install the driver for graphics, Wi-Fi and chipset from the manufacturer.</li>
<li>Open <strong>Settings → System → Activation</strong> and confirm the status.</li>
</ol>
<p>Need a license? Browse <a href="/category/windows">genuine Windows license keys</a>, and use the <a href="/blog/activation-key-in-nepal-windows-office-buying-guide">activation key buying guide for Nepal</a> to pick the right type. If you prefer not to do it yourself, our <a href="/category/installation-services">installation services</a> can help.</p>

<h2>Common installation problems and fixes</h2>
<ul>
<li><strong>USB does not appear in the boot menu:</strong> recreate the installer, try another USB port, or switch the BIOS boot mode to UEFI.</li>
<li><strong>"This PC can't run Windows 11":</strong> enable TPM 2.0 and Secure Boot in the BIOS.</li>
<li><strong>No drives shown during setup:</strong> load the storage driver from the manufacturer, or change the SATA mode as advised for your model.</li>
<li><strong>Stuck on a spinning logo:</strong> wait 20 minutes, then disconnect extra USB devices and retry.</li>
<li><strong>Watermark after install:</strong> the key or edition does not match. See our <a href="/blog/windows-11-activation-troubleshooting-guide">Windows 11 activation troubleshooting guide</a>.</li>
</ul>

<h2>After installing: secure and finish the setup</h2>
<p>Install your apps, then add protection with a trusted product from <a href="/category/antivirus-security">antivirus and security software</a>. Our <a href="/blog/new-pc-setup-nepal-genuine-windows-office-antivirus-checklist">new PC setup checklist</a> covers Office, antivirus and backups in the right order.</p>

<h2>When to get professional help</h2>
<p>Reinstalling one personal laptop is manageable. Rolling out Windows across an office, with user accounts, backups and shared devices, takes planning. <a href="https://hedztech.com" target="_blank" rel="noopener">Hedztech Private Limited</a> is a Nepal-based technology company that works on software, websites and business automation, and can support companies that need a structured IT rollout.</p>

<h2>Frequently asked questions</h2>
{"".join(f"<h3>{f['q']}</h3><p>{f['a']}</p>" for f in FAQ)}

<h2>Summary</h2>
<p>Check requirements, back up, create the installer from Microsoft's official tool, boot from USB, install, then update and activate. Follow those steps in order and a clean Windows 11 install takes about an hour.</p>
""".strip()

POST = {
    "slug": SLUG,
    "title": "Install Windows 11 from USB in Nepal: Step-by-Step Guide",
    "description": ("How to install Windows 11 from a USB drive in Nepal: requirements, installer creation, "
                    "boot keys, activation and fixes for common errors. For beginners."),
    "cover": IMG,
    "image": IMG,
    "coverAlt": ALT,
    "publishedAt": "2026-12-07",
    "tags": ["Windows 11", "Installation", "How-To"],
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
