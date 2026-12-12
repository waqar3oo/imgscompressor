#!/usr/bin/env python3
"""Build the homepage, keyword pages, sitemap, and the noindex /preview/seo/ copy.

Host URLs come only from site.config.js.
"""
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = (ROOT / "site.config.js").read_text()
ORIGIN = re.search(r'origin:\s*"([^"]+)"', CONFIG).group(1).rstrip("/")
BATCH_MAX = re.search(r"batchMax:\s*(\d+)", (ROOT / "assets" / "app.js").read_text()).group(1)

LINKS = [
    ("Home", ""),
    ("10 KB", "compress-image-to-10kb/"),
    ("20 KB", "compress-image-to-20kb/"),
    ("25 KB", "compress-image-to-25kb/"),
    ("30 KB", "compress-image-to-30kb/"),
    ("50 KB", "compress-image-to-50kb/"),
    ("100 KB", "compress-image-to-100kb/"),
    ("200 KB", "compress-image-to-200kb/"),
    ("Passport photo", "passport-photo-size/"),
    ("Signature", "signature-resize/"),
]


def words(html):
    text = re.sub(r"<[^>]+>", " ", html)
    return len(text.split())


def footer(depth):
    parts = []
    for label, href in LINKS:
        if href:
            url = ("../" * depth) + href
        else:
            url = "./" if depth == 0 else "../" * depth
        parts.append(f'<a href="{url}">{label}</a>')
    return (
        '<footer class="site-foot"><nav aria-label="Guides">\n  '
        + "\n  ".join(parts)
        + "\n</nav></footer>"
    )


def main_block(h1, lead, body, faqs):
    chevron = (
        '<span class="faq-chevron" aria-hidden="true">'
        '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
        'stroke-linejoin="round" focusable="false">'
        '<path d="m6 9 6 6 6-6"/></svg></span>'
    )
    faq = "\n".join(
        "    <details class=\"faq-item\"{open}>\n"
        "      <summary><span class=\"faq-question\">{q}</span>{chevron}</summary>\n"
        "      <div class=\"faq-answer\"><div class=\"faq-answer-inner\">"
        "<p>{a}</p></div></div>\n"
        "    </details>".format(
            open=" open" if i == 0 else "", q=q, a=a, chevron=chevron
        )
        for i, (q, a) in enumerate(faqs)
    )
    return (
        '<main class="seo" id="guide">\n'
        f"  <h1>{h1}</h1>\n"
        f'  <p class="lead">{lead}</p>\n'
        f"{body}\n"
        '  <section class="faq-section" aria-labelledby="faq-heading">\n'
        '    <h2 class="faq-heading" id="faq-heading">'
        "Frequently Asked Questions</h2>\n"
        '    <div class="faq">\n'
        f"{faq}\n"
        "    </div>\n"
        "  </section>\n"
        "</main>\n"
    )


def ld_json(url, description, faqs):
    web = {
        "@context": "https://schema.org",
        "@type": "WebApplication",
        "name": "ImgsCompressor",
        "url": url,
        "applicationCategory": "UtilitiesApplication",
        "operatingSystem": "Any",
        "browserRequirements": "Requires JavaScript and a modern browser",
        "isAccessibleForFree": True,
        "featureList": [
            "Compress an image to an exact KB limit",
            "Most photos compressed in under 1 second on a modern device",
            "JPEG, WebP, and PNG output",
            "Batch compression for up to " + BATCH_MAX + " images with ZIP download",
            "Photo and signature modes",
            "Paste, drag and drop, or choose files",
            "Private on-device processing with no uploads",
            "Works offline after the first visit",
        ],
        "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
        "description": description,
    }
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": a},
            }
            for q, a in faqs
        ],
    }
    return (
        '<script type="application/ld+json">\n'
        + json.dumps(web, ensure_ascii=False)
        + '\n</script>\n<script type="application/ld+json">\n'
        + json.dumps(faq, ensure_ascii=False)
        + "\n</script>"
    )


HOME_FAQS = [
    (
        "Does the photo leave this device?",
        "No. The browser compresses it locally and never uploads the picture or sends it to an account.",
    ),
    (
        "How fast is it?",
        "Most photos are compressed in under 1 second on a modern device, because there are no uploads and no waiting in a server queue. The result card shows the exact time for a single image, and batch mode shows the time for every file plus the total and average. Very large images, very tight targets, PNG output, or older devices can take longer.",
    ),
    (
        "What does the KB limit mean?",
        "The file is at or under the number you set, whether you download JPEG, WebP, or PNG. One KB is 1,000 bytes unless you switch the option to 1,024.",
    ),
    (
        "Why is a small original still rewritten?",
        "Saving through the canvas drops camera and location data that can sit inside the file you started with. The new file still stays under the limit.",
    ),
    (
        "Can I compress more than one picture?",
        "Yes. Batch uses the same mode, format, and limit for up to " + BATCH_MAX + " files, then packs the finished images into a ZIP.",
    ),
    (
        "What if one file cannot hit the limit?",
        "That row is marked as not reaching the target, and it is left out of the ZIP. The others still download.",
    ),
    (
        "Do the preset numbers match a specific form?",
        "No. They are convenient ceilings. If the form prints its own maximum, type that number.",
    ),
    (
        "Does the site work with no connection?",
        "Yes, after the first visit, which needs a connection. If your connection drops after the page loads, you can keep compressing and downloading offline, and the page can be installed as an app. Compression itself never contacts a server.",
    ),
    (
        "What happens if I refresh the page?",
        "Refreshing or closing the tab clears your uploaded images and compressed results, because they live only in this tab’s memory for privacy. Download first — the page warns you before refreshing or closing while undownloaded work exists. Even if the page reloads from the offline cache, the images and results are gone and you will need to add them again.",
    ),
    (
        "Which output format should I choose?",
        "JPEG suits almost every form. WebP is usually smaller at the same quality but some older portals reject it. PNG keeps original quality and transparency, so tight limits shrink the pixel size instead.",
    ),
    (
        "Can I paste an image instead of uploading it?",
        "Yes. Copy an image and press Ctrl+V or Cmd+V anywhere on the page. You can also drag files in, rotate a single photo, and share the result from supported phones.",
    ),
]

HOME_BODY = """
  <h2>Zero-wait compression</h2>
  <p>Most photos are compressed in under 1 second. There are no uploads and no waiting in a server queue — compression happens on your device, and the result card shows exactly how long it took. Batch mode goes further, timing every image and reporting the total and average, so a whole set of form photos can be finished in seconds.</p>
  <h2>How it works</h2>
  <ol>
    <li>Add one picture, paste it with Ctrl+V, or switch to Batch and add up to """ + BATCH_MAX + """.</li>
    <li>Choose Photo or Signature, pick JPEG, WebP, or PNG, then type a maximum or tap a preset.</li>
    <li>Press Compress (or Ctrl+Enter). Check the saving, then download or share the file, or grab a ZIP of every finished batch image.</li>
  </ol>
  <h2>Common size limits</h2>
  <p>The chips are shortcuts, not rules from any agency. Use the number the form itself prints.</p>
  <ul>
    <li>Job and application portals usually state a maximum in kilobytes. Set that exact ceiling.</li>
    <li>Passport, visa, and ID uploads differ by agency. Start from the figure on the page you are filing, then check the result is still a clear likeness.</li>
    <li>A signature scan is a separate file from a portrait. Signature mode cleans a pale background and keeps the ink dark.</li>
  </ul>
""".strip("\n")

PAGES = [
    {
        "slug": "",
        "title": "Compress Image to Exact KB Online — Free, Private, No Upload | ImgsCompressor",
        "description": "Compress most photos to an exact KB limit in under 1 second — JPEG, WebP, or PNG, batch up to " + BATCH_MAX + ", private on-device processing, no upload, no sign-up, works offline.",
        "h1": "Compress Image to Exact KB — Most Photos in Under a Second",
        "lead": "Set a maximum in kilobytes and download a JPEG, WebP, or PNG that stays under it — most photos are done in under 1 second. No uploads, no waiting in a server queue: compression happens on your device, and the tool works offline after your first visit.",
        "body": HOME_BODY,
        "faqs": HOME_FAQS,
        "mode": "photo",
        "preset": None,
    },
    {
        "slug": "compress-image-to-20kb",
        "title": "Compress Image to 20 KB | ImgsCompressor",
        "description": "Make a JPEG of 20 KB or less in the browser. Photo mode is ready at 20 KB, with the long side reduced before quality is chosen.",
        "h1": "Compress an Image to 20 KB",
        "lead": "This page opens Photo mode with 20 KB already filled in.",
        "body": """
  <h2>When 20 KB is the ceiling</h2>
  <p>Some upload boxes refuse a photograph the moment it passes a small limit, even by a fraction of a kilobyte. Twenty is that kind of ceiling. The compressor on this page is aimed at it from the start, so you do not have to type the number.</p>
  <p>A large camera file is shortened on its longest side to about 1,200 pixels before the quality search begins. That order keeps a face more readable than crushing a 4,000 pixel frame with quality alone. A picture that is already smaller is left at its own size. Nothing is stretched upward.</p>
  <p>The result line prints the real size, for example 19.4 KB of 20 KB. The downloaded name uses that same figure, such as portrait-19.4kb.jpg. Batch works here too: compress the first set, add more, then compress only the new files and download a ZIP.</p>
  <p>Change the number if the form asks for something else. Ten kilobytes is tighter, and fifty is the clearer middle size: <a href="../compress-image-to-10kb/">10 KB</a> and <a href="../compress-image-to-50kb/">50 KB</a>. A passport or visa upload should follow the figure on that application, which is why the <a href="../passport-photo-size/">passport photo</a> page does not pretend one size fits every country.</p>
""".strip("\n"),
        "faqs": [
            ("Is the file allowed to be exactly 20 KB?", "Yes. The check is at or under the target, using 1,000 bytes per KB unless you switch to 1,024."),
            ("Will a photo that is already 15 KB be copied unchanged?", "No. It is drawn again as a JPEG so camera metadata is not kept, and the new file still has to stay under 20 KB."),
            ("Why does a huge photo look soft at 20 KB?", "There are not many bytes left for detail. The long side is capped first so the softness is spread more evenly."),
        ],
        "mode": "photo",
        "preset": "20",
    },
    {
        "slug": "compress-image-to-50kb",
        "title": "Compress Image to 50 KB | ImgsCompressor",
        "description": "Compress a photo to 50 KB or less. The page starts at 50 KB and keeps the JPEG at or under that ceiling.",
        "h1": "Compress an Image to 50 KB",
        "lead": "Photo mode is selected and the maximum is 50 KB.",
        "body": """
  <h2>A middle size for forms and email</h2>
  <p>Fifty kilobytes is enough for a clearer portrait than a 20 KB cap, and it is still small enough for many portals and mail forms. This page starts there so the first press of Compress is already aimed at that ceiling.</p>
  <p>If the longest side is over 1,200 pixels, it is reduced to 1,200 before quality is searched. The search then keeps the largest JPEG that does not cross 50 KB. You can still type another number if the instructions are tighter or looser.</p>
  <p>The name on the download matches the size printed in the panel, rounded the same way. A batch of mixed JPG, PNG, and WebP files shares this limit. Pictures you add while a run is going stay marked Waiting until you compress the new ones.</p>
  <p>Do not use 50 KB when the instructions say 10 or 20. Those pages are separate: <a href="../compress-image-to-10kb/">10 KB</a> and <a href="../compress-image-to-20kb/">20 KB</a>. An original that is already under 50 KB is still re-encoded, so the download is not a byte-for-byte copy of the file you dropped in.</p>
""".strip("\n"),
        "faqs": [
            ("Does 50 KB mean the file will be exactly 50.0 KB?", "It will be as close as the encoder can get without going over. The panel shows the real size."),
            ("Can I compare before and after?", "Yes. After a single compress, drag the slider. The original stays on one side and the JPEG on the other."),
            ("What unit should I leave on?", "Leave 1 KB = 1,000 bytes unless the form explicitly says 1,024. A file under the 1,000-byte count is also under the 1,024-byte count."),
        ],
        "mode": "photo",
        "preset": "50",
    },
    {
        "slug": "compress-image-to-100kb",
        "title": "Compress Image to 100 KB | ImgsCompressor",
        "description": "Reduce a photo to 100 KB or less while keeping more detail. Photo mode opens with 100 KB selected.",
        "h1": "Compress an Image to 100 KB",
        "lead": "The maximum is set to 100 KB in Photo mode.",
        "body": """
  <h2>More room for texture</h2>
  <p>A 100 KB ceiling suits a portrait or a scan when the form allows it and you want hair, cloth, or printed text to stay easier to read. It is the roomier preset, not a substitute for a tighter exam rule.</p>
  <p>Originals longer than 1,600 pixels on the long side are brought to 1,600 first. Smaller originals are not enlarged. Quality is then chosen so the JPEG stops at or under 100 KB. The exact-size fields under More options still let you set a width and height when a form prints pixels as well as kilobytes.</p>
  <p>When the run ends, the button reads Compress again or Compress all. It should not stay on Compressing after the queue is done. The percentage beside the bar is dark blue on the white panel so it remains readable.</p>
  <p>Switch away from this page when the ceiling is small. <a href="../compress-image-to-10kb/">10 KB</a> and <a href="../compress-image-to-20kb/">20 KB</a> are the tight presets. <a href="../signature-resize/">Signature resize</a> starts in Signature mode rather than Photo mode.</p>
""".strip("\n"),
        "faqs": [
            ("Will 100 KB upscale a small scan?", "No. The long-side cap only shrinks pictures that are already larger than 1,600 pixels."),
            ("Can I compress a PNG to 100 KB?", "Yes. Keep JPEG output for most forms, or choose PNG or WebP to keep transparency. Either way the file lands at or under 100 KB."),
            ("Does the ZIP include a failed row?", "No. Only rows that finished under the limit are packed."),
        ],
        "mode": "photo",
        "preset": "100",
    },
    {
        "slug": "compress-image-to-10kb",
        "title": "Compress Image to 10 KB | ImgsCompressor",
        "description": "Make a JPEG of 10 KB or less in the browser. Photo mode opens at 10 KB. Expect a softer picture than at 20 or 50 KB.",
        "h1": "Compress an Image to 10 KB",
        "lead": "Photo mode opens with 10 KB filled in, the smallest preset.",
        "body": """
  <h2>The tightest preset</h2>
  <p>Ten kilobytes is a hard stop. Portals that ask for a tiny file reject anything larger, so this page starts at that ceiling and you do not have to type it. The same Photo mode, batch list, and ZIP download are here as on the other size pages.</p>
  <p>A large original is shortened on its longest side to about 1,200 pixels before quality is searched. A picture that is already smaller is not enlarged. There is very little room left for texture, so a face can look soft. That is the trade for fitting the limit, not a defect in the file.</p>
  <p>The panel prints the real size, such as 9.8 KB of 10 KB, and the download name uses that same figure. Camera and location data are not copied into the new JPEG, even when the original was already under 10 KB.</p>
  <p>If the result is too soft for the form, the form may allow more. <a href="../compress-image-to-20kb/">20 KB</a> and <a href="../compress-image-to-50kb/">50 KB</a> keep more detail. A portrait for a visa or ID should follow the number on that application, explained on the <a href="../passport-photo-size/">passport photo</a> page, rather than assuming 10 KB is universal.</p>
""".strip("\n"),
        "faqs": [
            ("Can the JPEG be exactly 10 KB?", "It stays at or under 10 KB. The line under the button shows the real size, which may be 9.6 KB or similar."),
            ("Why does the photo look blurry?", "Ten kilobytes cannot hold a sharp large portrait. Raising the limit, when the form allows it, is what restores detail."),
            ("Is 10 KB a standard passport size?", "No. This page is only the 10 KB tool. Passport and visa sites print their own maximum."),
        ],
        "mode": "photo",
        "preset": "10",
    },
    {
        "slug": "compress-image-to-25kb",
        "title": "Compress Image to 25 KB | ImgsCompressor",
        "description": "Compress a photo to 25 KB or less as JPEG, WebP, or PNG. Photo mode opens at 25 KB and the file stays at or under the limit.",
        "h1": "Compress an Image to 25 KB",
        "lead": "Photo mode is ready with 25 KB filled in. Paste, drop, or choose a picture to begin.",
        "body": """
  <h2>A common in-between ceiling</h2>
  <p>Twenty-five kilobytes turns up on application and exam portals that want a recognisable portrait without a heavy file. It sits between the very tight 10 and 20 KB limits and the clearer 50 KB size, so this page starts there and you do not have to type the number.</p>
  <p>A large camera photo is shortened on its longest side to about 1,200 pixels before quality is chosen, which keeps a face more readable than crushing a huge frame with quality alone. Smaller pictures keep their own size and are never stretched upward. JPEG is selected by default because most forms accept it; WebP and PNG are one tap away when a form names them.</p>
  <p>The result panel prints the real size and how much you saved, for example 24.6 KB of 25 KB, and the download name matches it. Batch mode applies the same ceiling to up to 100 pictures and packs the finished files into a ZIP.</p>
  <p>If the form actually says 20 or 30, use that number instead: <a href="../compress-image-to-20kb/">20 KB</a> and <a href="../compress-image-to-30kb/">30 KB</a> are ready-made pages. A signature is a separate upload with its own limit, covered by <a href="../signature-resize/">signature resize</a>.</p>
""".strip("\n"),
        "faqs": [
            ("Can the file be exactly 25 KB?", "It stays at or under 25 KB. The panel shows the real size, which is usually a little below the ceiling."),
            ("Can I paste the photo instead of choosing a file?", "Yes. Copy the image and press Ctrl+V or Cmd+V on this page."),
            ("Does 25 KB remove camera location data?", "Yes. The picture is redrawn in the browser, so camera and location data are not copied into the download."),
        ],
        "mode": "photo",
        "preset": "25",
    },
    {
        "slug": "compress-image-to-30kb",
        "title": "Compress Image to 30 KB | ImgsCompressor",
        "description": "Reduce a photo or signature to 30 KB or less in the browser. JPEG, WebP, or PNG output, batch ZIP, and no upload.",
        "h1": "Compress an Image to 30 KB",
        "lead": "The maximum is set to 30 KB in Photo mode, ready for the number many forms print.",
        "body": """
  <h2>Thirty kilobytes, without the guesswork</h2>
  <p>Plenty of job, admission, and identity forms cap a photograph at 30 KB and reject anything larger without explaining by how much. This page opens with that ceiling already set, so the first press of Compress is aimed at the right target.</p>
  <p>Originals longer than about 1,200 pixels on the long side are reduced first, then quality is searched so the file stops at or under 30 KB. That order protects faces and printed text better than quality alone. You can rotate a sideways phone photo, set an exact pixel size under More options, and compare before and after with the slider.</p>
  <p>JPEG is the default because portals accept it almost everywhere. Choose WebP for a smaller file at similar quality, or PNG when transparency matters; PNG reaches tight limits by shrinking dimensions instead. The result line shows the saving as a percentage.</p>
  <p>Need a different ceiling? <a href="../compress-image-to-25kb/">25 KB</a> is slightly tighter and <a href="../compress-image-to-50kb/">50 KB</a> keeps more detail. For a portrait upload, follow the figure on the application itself, as explained on the <a href="../passport-photo-size/">passport photo</a> page.</p>
""".strip("\n"),
        "faqs": [
            ("Is 30 KB enough for a clear portrait?", "Usually yes for a form-sized photo. If the result looks soft, check whether the form allows 50 KB."),
            ("Can I compress many photos to 30 KB at once?", "Yes. Batch applies the same limit to up to 100 images and downloads them as a ZIP."),
            ("Will this work without an internet connection?", "After the first visit, yes. The tool is cached on your device and compression happens locally."),
        ],
        "mode": "photo",
        "preset": "30",
    },
    {
        "slug": "compress-image-to-200kb",
        "title": "Compress Image to 200 KB | ImgsCompressor",
        "description": "Compress a photo to 200 KB or less while keeping detail. JPEG, WebP, or PNG, batch mode, private on-device processing.",
        "h1": "Compress an Image to 200 KB",
        "lead": "Photo mode opens at 200 KB, the roomiest preset, for forms and email that allow a larger file.",
        "body": """
  <h2>When the form allows a bigger file</h2>
  <p>Two hundred kilobytes is generous for a portrait or a document scan: hair, cloth, and small print stay readable, and the file is still far smaller than a raw camera photo. Use this page when the instructions name 200 KB, or when an email or portal limit sits in that range.</p>
  <p>Because the ceiling is roomy, the compressor keeps more of the original. Quality is searched so the download stops at or under 200 KB without shrinking the picture more than needed, and smaller originals are never enlarged. Exact width and height fields are available under More options when a form prints pixel dimensions as well.</p>
  <p>JPEG remains the safest choice for uploads. WebP usually reaches the same visual quality in fewer kilobytes, and PNG keeps transparency for logos and signatures. Batch mode compresses up to 100 images to the same ceiling and returns a ZIP, all on this device.</p>
  <p>Do not use 200 KB when the form asks for less. The tighter pages are <a href="../compress-image-to-50kb/">50 KB</a> and <a href="../compress-image-to-100kb/">100 KB</a>, and a signature normally has its own smaller limit on the <a href="../signature-resize/">signature resize</a> page.</p>
""".strip("\n"),
        "faqs": [
            ("Will a small photo be enlarged to 200 KB?", "No. If the original is already under the limit it is re-encoded to remove metadata, but it is not padded or upscaled."),
            ("Is 200 KB good for email attachments?", "Yes. It is small enough for strict inboxes while keeping a photo or scan easy to read."),
            ("Can I share the result from my phone?", "On supported phones, yes. After compressing, a Share result button appears next to Download."),
        ],
        "mode": "photo",
        "preset": "200",
    },
    {
        "slug": "passport-photo-size",
        "title": "Passport Photo Size for Online Forms | ImgsCompressor",
        "description": "Compress a passport-style photo to the KB limit on your application. Photo mode starts at 50 KB. Use the number the form prints.",
        "h1": "Passport Photo Size for an Online Application",
        "lead": "Photo mode starts at 50 KB, a practical middle size when you still need to type the form’s own limit.",
        "body": """
  <h2>Read the form, then set the ceiling</h2>
  <p>Online passport, visa, and identity uploads do not share one file size. One site asks for a small JPEG, another allows a larger one, and some also ask for pixel dimensions or a plain background. This page does not invent a worldwide rule. It opens the compressor so you can meet the number printed on the application you are filling.</p>
  <p>Fifty kilobytes is already selected only as a starting point. Replace it with the maximum on the form before you press Compress. If that form also states width and height, enter both under More options. Leaving them blank keeps the shape of the photo you uploaded and only controls the file size.</p>
  <p>The JPEG is built in the browser. Location and camera data from the original are not carried into the download, and the file name matches the size shown on screen. Check the likeness before you upload: a limit that is very small will look softer, which you can compare with the slider.</p>
  <p>A signature, when the same form asks for one, is a different image. Use <a href="../signature-resize/">signature resize</a> and the limit printed next to the signature, which is often not the portrait’s number. Exact ceilings of <a href="../compress-image-to-20kb/">20 KB</a> and <a href="../compress-image-to-100kb/">100 KB</a> are separate pages if the form names those.</p>
""".strip("\n"),
        "faqs": [
            ("Is 50 KB the official passport size?", "No. Fifty is only the number this page starts with. Type the maximum written on the application."),
            ("Will this crop the photo to a passport shape?", "Only if you enter both a width and a height. Otherwise the original proportions stay, and the tool limits the kilobytes."),
            ("Does the tool submit the application?", "No. It only prepares the image file on this device. You still upload that file on the agency’s own site."),
        ],
        "mode": "photo",
        "preset": "50",
    },
    {
        "slug": "signature-resize",
        "title": "Resize a Signature for an Online Form | ImgsCompressor",
        "description": "Turn a signature scan into a small JPEG, WebP, or PNG. Signature mode opens at 20 KB, with a clean background and dark ink. Change the KB if the form prints one.",
        "h1": "Resize a Signature Scan to a Small File",
        "lead": "Signature mode is on, with 20 KB selected as a starting point when the form does not print a size.",
        "body": """
  <h2>A scan, not a portrait</h2>
  <p>Sign on plain white paper with black or blue ink. Photograph it straight down, or scan it, and keep the frame tight so the desk does not fill the file. This page starts in Signature mode. Clean background and grayscale are both on: pale paper is pushed toward white, and the ink stays dark.</p>
  <p>Twenty kilobytes is a practical start, not a universal rule. If the advert prints 10 KB, 30 KB, or a range, type that number. The file will stop at or under whatever you set, and the file name will use the real size shown on the screen. JPEG is the safe default; PNG with a transparent background is there when a form asks for it.</p>
  <p>You can turn the two signature options off under the mode switch if the form wants the scan left untouched apart from size. Exact width and height, when a form states them, sit under More options. Leaving both blank keeps the crop you already made.</p>
  <p>Photograph limits are separate from a signature. The <a href="../passport-photo-size/">passport photo</a> page is for a portrait upload, and <a href="../compress-image-to-20kb/">20 KB</a> is only a starting ceiling when the form is silent.</p>
""".strip("\n"),
        "faqs": [
            ("Should I upload the original camera photo?", "No. Use the file this page downloads. The original is often far larger than a form accepts, and it can carry location data."),
            ("What if 20 KB makes the ink break up?", "Raise the maximum to the number printed on the form. A slightly larger ceiling keeps the stroke clearer."),
            ("Does grayscale remove a blue pen?", "It turns the colour into dark gray tones. The stroke should remain. If it fades, turn grayscale off and compress again."),
        ],
        "mode": "signature",
        "preset": "20",
    },
]


def esc_attr(value):
    return (
        value.replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("<", "&lt;")
    )


def extract_assets(html):
    css_path = ROOT / "assets" / "app.css"
    js_path = ROOT / "assets" / "app.js"
    style = re.search(r"<style>\n(.*)\n  </style>", html, re.S)
    script = re.search(r"<script>\n(  \(function \(\) \{.*?\n  \}\)\(\);)\n  </script>", html, re.S)
    if style and script:
        css_path.write_text(style.group(1).strip() + "\n")
        js_path.write_text(script.group(1).strip() + "\n")
        html = html.replace(style.group(0), '<link rel="stylesheet" href="assets/app.css">')
        html = html.replace(script.group(0), '<script src="assets/app.js"></script>')
    elif not css_path.exists() or not js_path.exists():
        raise SystemExit("index.html has no inline app and assets/app.css is missing")
    return html


def set_head(html, page, canonical, noindex):
    title = esc_attr(page["title"])
    desc = esc_attr(page["description"])
    html = re.sub(r"<title>.*?</title>", f"<title>{title}</title>", html, count=1)
    html = re.sub(
        r'<meta name="description" content="[^"]*">',
        f'<meta name="description" content="{desc}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<link rel="canonical" href="[^"]*">',
        f'<link rel="canonical" href="{canonical}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:title" content="[^"]*">',
        f'<meta property="og:title" content="{title}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:description" content="[^"]*">',
        f'<meta property="og:description" content="{desc}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:url" content="[^"]*">',
        f'<meta property="og:url" content="{canonical}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta property="og:image" content="[^"]*">',
        f'<meta property="og:image" content="{ORIGIN}/og-image.png">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:title" content="[^"]*">',
        f'<meta name="twitter:title" content="{title}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:description" content="[^"]*">',
        f'<meta name="twitter:description" content="{desc}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:url" content="[^"]*">',
        f'<meta name="twitter:url" content="{canonical}">',
        html,
        count=1,
    )
    html = re.sub(
        r'<meta name="twitter:image" content="[^"]*">',
        f'<meta name="twitter:image" content="{ORIGIN}/og-image.png">',
        html,
        count=1,
    )
    html = re.sub(r'\n  <meta name="robots" content="noindex">', "", html)
    if noindex:
        html = html.replace(
            '<meta charset="utf-8">',
            '<meta charset="utf-8">\n  <meta name="robots" content="noindex">',
            1,
        )
    block = ld_json(canonical, page["description"], page["faqs"])
    html = re.sub(
        r'\n\s*<script type="application/ld\+json">.*?</script>\s*<script type="application/ld\+json">.*?</script>',
        "",
        html,
        count=1,
        flags=re.S,
    )
    html = html.replace(
        '<meta name="twitter:image" content="' + ORIGIN + '/og-image.png">',
        '<meta name="twitter:image" content="' + ORIGIN + '/og-image.png">\n  ' + block,
        1,
    )
    return html


def retarget(html, depth):
    prefix = "../" * depth
    if depth:
        html = html.replace('href="assets/', f'href="{prefix}assets/')
        html = html.replace('href="site.webmanifest"', f'href="{prefix}site.webmanifest"')
        html = html.replace('src="assets/app.js"', f'src="{prefix}assets/app.js"')
        html = html.replace('<a class="brand" href="./"', '<a class="brand" href="' + prefix + '"', 1)
    return html


def apply_page(html, page, depth):
    mode = page["mode"]
    preset = page["preset"]
    attrs = f'data-mode="{mode}"'
    if preset:
        attrs += f' data-preset="{preset}"'
    html = re.sub(r"<body[^>]*>", f"<body {attrs}>", html, count=1)
    block = "<!-- page-copy:start -->\n" + main_block(page["h1"], page["lead"], page["body"], page["faqs"]) + footer(depth) + "\n<!-- page-copy:end -->"
    if "<!-- page-copy:start -->" in html:
        html = re.sub(r"<!-- page-copy:start -->.*?<!-- page-copy:end -->", block, html, count=1, flags=re.S)
    else:
        html = html.replace(
            '  <input id="file"',
            "  " + block + '\n  <input id="file"',
            1,
        )
    return html


def public_url(slug, preview):
    path = "/preview/seo/" if preview else "/"
    if slug:
        path += slug + "/"
    return ORIGIN + path


def write_tree(base_html, preview):
    out_root = ROOT / "preview" / "seo" if preview else ROOT
    for page in PAGES:
        depth = 0 if not page["slug"] else 1
        html = retarget(base_html, depth)
        html = apply_page(html, page, depth)
        html = set_head(html, page, public_url(page["slug"], preview), preview)
        dest = out_root / page["slug"] / "index.html" if page["slug"] else out_root / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html)
        if page["slug"]:
            count = words(page["body"])
            if not 150 <= count <= 300:
                raise SystemExit(f"{page['slug']} guide is {count} words")
    if preview:
        assets = out_root / "assets"
        if assets.exists():
            shutil.rmtree(assets)
        shutil.copytree(ROOT / "assets", assets)
        shutil.copy(ROOT / "site.webmanifest", out_root / "site.webmanifest")
        if (ROOT / "sw.js").exists():
            shutil.copy(ROOT / "sw.js", out_root / "sw.js")


def write_robots_and_sitemap():
    urls = [public_url(p["slug"], False) for p in PAGES]
    body = ["User-agent: *", "Allow: /", "Disallow: /preview/", "", "Sitemap: " + ORIGIN + "/sitemap.xml", ""]
    (ROOT / "robots.txt").write_text("\n".join(body))
    locs = "\n".join(f"  <url><loc>{u}</loc></url>" for u in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + locs
        + "\n</urlset>\n"
    )


def main():
    html = (ROOT / "index.html").read_text()
    html = extract_assets(html)
    # Homepage shell is depth 0 and is the base other pages clone before retarget.
    home = next(p for p in PAGES if p["slug"] == "")
    html = apply_page(html, home, 0)
    html = set_head(html, home, public_url("", False), False)
    (ROOT / "index.html").write_text(html)
    write_tree(html, preview=False)
    write_robots_and_sitemap()
    keep = {p["slug"] for p in PAGES if p["slug"]}
    for child in ROOT.iterdir():
        if child.is_dir() and (child / "index.html").exists() and child.name not in keep:
            shutil.rmtree(child)
    preview = ROOT / "preview"
    if preview.exists():
        shutil.rmtree(preview)
    print("origin", ORIGIN)
    print("pages", len(PAGES))


if __name__ == "__main__":
    main()
