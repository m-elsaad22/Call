T = (
    '<table style="width:100%;border-collapse:collapse;margin:16px 0;">'
    '<thead><tr style="background:#004b93;color:#fff;">'
)
TH = '<th style="padding:10px;text-align:right;">'
TD = '<td style="padding:10px;border-bottom:1px solid #e2e8f0;">'
TR1 = '<tr style="background:#f4f8fd;">'
TR0 = "<tr>"


def table(headers, rows):
    h = T + "".join(f"{TH}{x}</th>" for x in headers) + "</tr></thead><tbody>"
    body = []
    for i, row in enumerate(rows):
        tr = TR1 if i % 2 == 0 else TR0
        body.append(tr + "".join(f"{TD}{c}</td>" for c in row) + "</tr>")
    return h + "".join(body) + "</tbody></table>"


SHADE = {
    "ad": "https://www.rukn-eltatawer.com/shade-installation-abu-dhabi/",
    "dxb": "https://www.rukn-eltatawer.com/shade-installation-dubai/",
    "shj": "https://www.rukn-eltatawer.com/shade-installation-sharjah/",
    "ajm": "https://www.rukn-eltatawer.com/shade-installation-ajman/",
    "rak": "https://www.rukn-eltatawer.com/shade-installation-ras-al-khaimah/",
    "fuj": "https://www.rukn-eltatawer.com/shade-installation-fujairah/",
    "uaq": "https://www.rukn-eltatawer.com/shade-installation-umm-al-quwain/",
    "ain": "https://www.rukn-eltatawer.com/shade-installation-al-ain/",
}
PERGOLA = {
    "ad": "https://www.rukn-eltatawer.com/pergola-installation-abu-dhabi/",
    "dxb": "https://www.rukn-eltatawer.com/pergola-installation-dubai/",
    "shj": "https://www.rukn-eltatawer.com/pergola-installation-sharjah/",
    "ajm": "https://www.rukn-eltatawer.com/pergola-installation-ajman/",
    "rak": "https://www.rukn-eltatawer.com/pergola-installation-ras-al-khaimah/",
    "fuj": "https://www.rukn-eltatawer.com/pergola-installation-fujairah/",
    "uaq": "https://www.rukn-eltatawer.com/pergola-installation-umm-al-quwain/",
    "ain": "https://www.rukn-eltatawer.com/pergola-installation-al-ain/",
}
ARBOR = {
    "ad": "https://www.rukn-eltatawer.com/wooden-arbor-installation-abu-dhabi/",
    "dxb": "https://www.rukn-eltatawer.com/wooden-arbor-installation-dubai/",
    "shj": "https://www.rukn-eltatawer.com/wooden-arbor-installation-sharjah/",
    "ajm": "https://www.rukn-eltatawer.com/wooden-arbor-installation-ajman/",
    "rak": "https://www.rukn-eltatawer.com/wooden-arbor-installation-ras-al-khaimah/",
    "fuj": "https://www.rukn-eltatawer.com/wooden-arbor-installation-fujairah/",
    "uaq": "https://www.rukn-eltatawer.com/wooden-arbor-installation-umm-al-quwain/",
    "ain": "https://www.rukn-eltatawer.com/wooden-arbor-installation-al-ain/",
}
