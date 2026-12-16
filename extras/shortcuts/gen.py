#!/usr/bin/env python3
"""Builds the missionctl iPhone shortcuts as signed .shortcut files.

Each shortcut writes one flat JSON file to iCloud Drive/Shortcuts/missionctl/inbox/
({"art", "zeit", …fields}); `missionctl inbox` on the Mac books it. Pick lists come from
missionctl/listen.json, which the Mac writes. No health data: there is no medication shortcut.

Run on a Mac:  python3 extras/shortcuts/gen.py   (needs /usr/bin/shortcuts for signing)
"""
import os
import plistlib
import subprocess
import sys
import tempfile
import time
import uuid

OUT = os.path.dirname(os.path.abspath(__file__))
OBJ = "￼"  # placeholder Shortcuts uses for an inline variable


def ref(uid, name):
    return {"OutputUUID": uid, "Type": "ActionOutput", "OutputName": name}


def var(uid, name):
    """A whole parameter that is just one action's output."""
    return {"Value": ref(uid, name), "WFSerializationType": "WFTextTokenAttachment"}


def text(*parts):
    """A text parameter: plain strings and (uid, name) outputs, joined."""
    s, att = "", {}
    for p in parts:
        if isinstance(p, tuple):
            att["{%d, 1}" % len(s)] = ref(*p)
            s += OBJ
        else:
            s += p
    if not att:
        return s
    return {"Value": {"string": s, "attachmentsByRange": att}, "WFSerializationType": "WFTextTokenString"}


class Shortcut:
    def __init__(self, name, glyph, color):
        self.name, self.actions = name, []
        self.glyph, self.color = glyph, color

    def add(self, ident, params, out=None):
        uid = str(uuid.uuid4()).upper()
        p = dict(params)
        p["UUID"] = uid
        self.actions.append({"WFWorkflowActionIdentifier": "is.workflow.actions." + ident, "WFWorkflowActionParameters": p})
        return (uid, out) if out else None

    # building blocks -------------------------------------------------------
    def listen(self, key):
        f = self.add("documentpicker.open", {"WFGetFilePath": "missionctl/listen.json", "WFShowFilePicker": False,
                                             "WFFileErrorIfNotFound": True}, "File")
        d = self.add("detect.dictionary", {"WFInput": var(*f)}, "Dictionary")
        return self.add("getvalueforkey", {"WFInput": var(*d), "WFDictionaryKey": key}, "Dictionary Value")

    def choose(self, items, prompt):
        return self.add("choosefromlist", {"WFInput": var(*items), "WFChooseFromListActionPrompt": prompt}, "Chosen Item")

    def ask(self, prompt, kind="Text", default=None):
        p = {"WFAskActionPrompt": prompt, "WFInputType": kind}
        if default is not None:
            p["WFAskActionDefaultAnswer"] = default
        return self.add("ask", p, "Provided Input")

    def stamp(self):
        """(iso time, unique file stem, random suffix) for one entry"""
        now = {"Value": {"string": OBJ, "attachmentsByRange": {"{0, 1}": {"Type": "CurrentDate"}}},
               "WFSerializationType": "WFTextTokenString"}
        iso = self.add("format.date", {"WFDateFormatStyle": "ISO 8601", "WFISO8601IncludeTime": True, "WFDate": now}, "Formatted Date")
        fname = self.add("format.date", {"WFDateFormatStyle": "Custom", "WFDateFormat": "yyyy-MM-dd'T'HH-mm-ss", "WFDate": now}, "Formatted Date")
        rnd = self.add("number.random", {"WFRandomNumberMinimum": 1000, "WFRandomNumberMaximum": 9999}, "Random Number")
        return iso, fname, rnd

    def entry(self, art, fields):
        """Dictionary {art, zeit, **fields} saved as inbox/<stamp>-<art>-<rnd>.json; returns the stem."""
        iso, fname, rnd = self.stamp()
        items = [("art", art), ("zeit", (iso,))] + list(fields.items())
        dict_items = []
        for k, v in items:
            val = text(*v) if isinstance(v, tuple) else v
            dict_items.append({"WFItemType": 0, "WFKey": k, "WFValue": val})
        d = self.add("dictionary", {"WFItems": {"Value": {"WFDictionaryFieldValueItems": dict_items},
                                                "WFSerializationType": "WFDictionaryFieldValue"}}, "Dictionary")
        self.add("documentpicker.save", {"WFInput": var(*d), "WFAskWhereToSave": False, "WFSaveFileOverwrite": True,
                                         "WFFileDestinationPath": text("missionctl/inbox/", fname, "-" + art + "-", rnd, ".json")})
        return fname, rnd

    def notify(self, msg):
        self.add("notification", {"WFNotificationActionBody": msg, "WFNotificationActionSound": False})

    def write(self):
        plist = {
            "WFWorkflowActions": self.actions,
            "WFWorkflowClientVersion": "2605.0.5",
            "WFWorkflowMinimumClientVersion": 900,
            "WFWorkflowMinimumClientVersionString": "900",
            "WFWorkflowIcon": {"WFWorkflowIconStartColor": self.color, "WFWorkflowIconGlyphNumber": self.glyph},
            "WFWorkflowImportQuestions": [],
            "WFWorkflowInputContentItemClasses": [],
            "WFWorkflowOutputContentItemClasses": [],
            "WFWorkflowTypes": [],
            "WFWorkflowHasShortcutInputVariables": False,
            "WFQuickActionSurfaces": [],
        }
        with tempfile.NamedTemporaryFile(suffix=".shortcut", delete=False) as f:
            plistlib.dump(plist, f, fmt=plistlib.FMT_BINARY)
        out = os.path.join(OUT, self.name + ".shortcut")
        for _ in range(4):  # `shortcuts sign` fails now and then with "The file doesn't exist"
            r = subprocess.run(["shortcuts", "sign", "--mode", "anyone", "--input", f.name, "--output", out],
                               capture_output=True, text=True)
            if r.returncode == 0 and os.path.exists(out):
                break
            time.sleep(2)
        os.unlink(f.name)
        if r.returncode != 0 or not os.path.exists(out):
            sys.exit(f"signing {self.name} failed: {r.stderr.strip() or r.stdout.strip()}")
        print("✓", out)


GREEN, BLUE, ORANGE, PURPLE, GRAY = 431817727, 463140863, 4251333119, 2071128575, 255  # Shortcuts icon colours
GLYPH = 59511  # generic

# mc Ausgabe: amount, category from the Mac's list, optional note
s = Shortcut("mc Ausgabe", GLYPH, GREEN)
betrag = s.ask("Betrag in €", "Number")
kat = s.choose(s.listen("kategorien"), "Kategorie")
notiz = s.ask("Notiz (optional)", "Text", "")
s.entry("ausgabe", {"betrag": (betrag,), "kategorie": (kat,), "notiz": (notiz,)})
s.notify("Ausgabe gespeichert, der Mac verbucht sie.")
s.write()

# mc Beleg: photo → JPEG next to its JSON
s = Shortcut("mc Beleg", GLYPH, ORANGE)
photo = s.add("takephoto", {"WFCameraCaptureShowPreview": True}, "Photo")
jpg = s.add("image.convert", {"WFInput": var(*photo), "WFImageFormat": "JPEG", "WFImagePreserveMetadata": False}, "Converted Image")
iso, fname, rnd = s.stamp()
s.add("documentpicker.save", {"WFInput": var(*jpg), "WFAskWhereToSave": False, "WFSaveFileOverwrite": True,
                              "WFFileDestinationPath": text("missionctl/inbox/", fname, "-beleg-", rnd, ".jpg")})
d = s.add("dictionary", {"WFItems": {"Value": {"WFDictionaryFieldValueItems": [
    {"WFItemType": 0, "WFKey": "art", "WFValue": "beleg"},
    {"WFItemType": 0, "WFKey": "zeit", "WFValue": text(iso)},
    {"WFItemType": 0, "WFKey": "datei", "WFValue": text(fname, "-beleg-", rnd, ".jpg")},
]}, "WFSerializationType": "WFDictionaryFieldValue"}}, "Dictionary")
s.add("documentpicker.save", {"WFInput": var(*d), "WFAskWhereToSave": False, "WFSaveFileOverwrite": True,
                              "WFFileDestinationPath": text("missionctl/inbox/", fname, "-beleg-", rnd, ".json")})
s.notify("Beleg gespeichert, der Mac liest ihn aus.")
s.write()

# mc Gewohnheit: pick one of today's open habits
s = Shortcut("mc Gewohnheit", GLYPH, PURPLE)
h = s.choose(s.listen("offene_gewohnheiten"), "Welche Gewohnheit ist erledigt?")
s.entry("gewohnheit", {"name": (h,)})
s.notify("Abgehakt.")
s.write()

# mc Timer Start / Stopp
s = Shortcut("mc Timer Start", GLYPH, BLUE)
auf = s.ask("Woran arbeitest du?", "Text")
proj = s.choose(s.listen("projekte"), "Projekt")
s.entry("timer", {"aktion": "start", "aufgabe": (auf,), "projekt": (proj,)})
s.notify("Timer läuft ab jetzt.")
s.write()

s = Shortcut("mc Timer Stopp", GLYPH, BLUE)
s.entry("timer", {"aktion": "stop"})
s.notify("Timer gestoppt.")
s.write()

# mc Übersicht: open the page the Mac wrote
s = Shortcut("mc Übersicht", GLYPH, GRAY)
f = s.add("documentpicker.open", {"WFGetFilePath": "missionctl/uebersicht.html", "WFShowFilePicker": False,
                                  "WFFileErrorIfNotFound": True}, "File")
s.add("previewdocument", {"WFInput": var(*f)})
s.write()
