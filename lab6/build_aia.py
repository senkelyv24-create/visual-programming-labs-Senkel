# -*- coding: utf-8 -*-
"""Собирает lab6/exports/lab6-senkel.aia — проект Kodular/App Inventor."""

import json
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "exports" / "lab6-senkel.aia"
PACKAGE = "appinventor/ai_senkelyv24/lab6_senkel_hello"
MAIN = "appinventor.ai_senkelyv24.lab6_senkel_hello.Screen1"


def esc(value):
    return escape(str(value), {"'": "&apos;", '"': "&quot;"})


def text(value):
    return '<block type="text"><field name="TEXT">%s</field></block>' % esc(value)


def join(parts):
    sockets = "".join(
        '<value name="ADD%d">%s</value>' % (index, part) for index, part in enumerate(parts)
    )
    return '<block type="text_join"><mutation items="%d"></mutation>%s</block>' % (
        len(parts),
        sockets,
    )


def get_text(component_type, name):
    return (
        '<block type="component_set_get">'
        '<mutation component_type="%s" set_or_get="get" property_name="Text" '
        'is_generic="false" instance_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR">%s</field>'
        '<field name="PROP">Text</field>'
        "</block>"
    ) % (component_type, name, name)


def set_text(component_type, name, value_xml):
    return (
        '<block type="component_set_get">'
        '<mutation component_type="%s" set_or_get="set" property_name="Text" '
        'is_generic="false" instance_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR">%s</field>'
        '<field name="PROP">Text</field>'
        '<value name="VALUE">%s</value>'
        "</block>"
    ) % (component_type, name, name, value_xml)


def method(component_type, name, method_name, args):
    sockets = "".join(
        '<value name="ARG%d">%s</value>' % (index, arg) for index, arg in enumerate(args)
    )
    return (
        '<block type="component_method">'
        '<mutation component_type="%s" method_name="%s" is_generic="false" '
        'instance_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR">%s</field>'
        "%s"
        "</block>"
    ) % (component_type, method_name, name, name, sockets)


def is_empty(value_xml):
    return '<block type="text_isEmpty"><value name="VALUE">%s</value></block>' % value_xml


def logic_not(value_xml):
    return '<block type="logic_negate"><value name="BOOL">%s</value></block>' % value_xml


def logic_or(left, right):
    return (
        '<block type="logic_operation"><field name="OP">OR</field>'
        '<value name="A">%s</value><value name="B">%s</value></block>'
    ) % (left, right)


def logic_eq(left, right):
    return (
        '<block type="logic_compare"><field name="OP">EQ</field>'
        '<value name="A">%s</value><value name="B">%s</value></block>'
    ) % (left, right)


def if_else(condition, when_true, when_false):
    return (
        '<block type="controls_if"><mutation else="1"></mutation>'
        '<value name="IF0">%s</value>'
        '<statement name="DO0">%s</statement>'
        '<statement name="ELSE">%s</statement>'
        "</block>"
    ) % (condition, when_true, when_false)


def seq(blocks):
    result = blocks[-1]
    for block in reversed(blocks[:-1]):
        cut = block.rfind("</block>")
        result = block[:cut] + "<next>" + result + "</next></block>"
    return result


def event(component_type, name, event_name, body, x, y):
    return (
        '<block type="component_event" x="%d" y="%d">'
        '<mutation component_type="%s" is_generic="false" instance_name="%s" '
        'event_name="%s"></mutation>'
        '<field name="COMPONENT_SELECTOR">%s</field>'
        '<statement name="DO">%s</statement>'
        "</block>"
    ) % (x, y, component_type, name, event_name, name, body)


def open_screen(screen_name):
    return (
        '<block type="controls_openAnotherScreen"><value name="SCREEN">%s</value></block>'
        % text(screen_name)
    )


def close_screen():
    return '<block type="controls_closeScreen"></block>'


def math_add(left, right):
    return (
        '<block type="math_add"><value name="NUM0">%s</value><value name="NUM1">%s</value></block>'
        % (left, right)
    )


def math_sub(left, right):
    return (
        '<block type="math_subtract"><value name="A">%s</value><value name="B">%s</value></block>'
        % (left, right)
    )


def screen_xml(blocks):
    body = "\n".join(blocks)
    xml = '<xml xmlns="http://www.w3.org/1999/xhtml">\n%s\n</xml>\n' % body
    ET.fromstring(xml)
    return xml


def component(name, type_name, version, uuid, props=None, children=None):
    data = {"$Name": name, "$Type": type_name, "$Version": str(version), "Uuid": str(uuid)}
    if props:
        data.update(props)
    if children:
        data["$Components"] = children
    return data


def scm(properties):
    payload = {
        "authURL": ["ai2.appinventor.mit.edu"],
        "YaVersion": "214",
        "Source": "Form",
        "Properties": properties,
    }
    return "#|\n$JSON\n%s\n|#\n" % json.dumps(payload, ensure_ascii=False, separators=(",", ":"))


def screen1_properties():
    row = component(
        "ButtonRow",
        "HorizontalArrangement",
        4,
        8,
        {"AlignHorizontal": 3, "Width": -2},
        [
            component(
                "SpeakButton",
                "Button",
                6,
                9,
                {"Text": "Озвучить", "Width": -2, "BackgroundColor": "&HFF1B4332", "TextColor": "&HFFFFFFFF", "FontSize": 16},
            ),
            component(
                "AboutButton",
                "Button",
                6,
                10,
                {"Text": "О приложении", "Width": -2, "BackgroundColor": "&HFF2D6A4F", "TextColor": "&HFFFFFFFF", "FontSize": 16},
            ),
        ],
    )
    column = component(
        "MainColumn",
        "VerticalArrangement",
        4,
        1,
        {"AlignHorizontal": 3, "Width": -2},
        [
            component("SurnameLabel", "Label", 5, 2, {"Text": "Senkel", "FontBold": True, "FontSize": 20, "TextColor": "&HFF1B4332"}),
            component("TitleLabel", "Label", 5, 3, {"Text": "Введите имя", "FontSize": 22, "TextColor": "&HFF081C15"}),
            component("NameBox", "TextBox", 6, 4, {"Hint": "Ваше имя", "Width": -2, "FontSize": 18}),
            component(
                "GreetButton",
                "Button",
                6,
                5,
                {"Text": "Поздороваться", "Width": -2, "BackgroundColor": "&HFF1B4332", "TextColor": "&HFFFFFFFF", "FontSize": 18},
            ),
            component("ResultLabel", "Label", 5, 6, {"Text": "Здесь будет приветствие", "FontSize": 18, "TextColor": "&HFF081C15"}),
            row,
            component(
                "SiteButton",
                "Button",
                6,
                11,
                {"Text": "Сайт ГрГУ", "Width": -2, "BackgroundColor": "&HFF081C15", "TextColor": "&HFFFFFFFF", "FontSize": 16},
            ),
        ],
    )
    return {
        "$Name": "Screen1",
        "$Type": "Form",
        "$Version": "28",
        "Uuid": "0",
        "AppName": "Senkel Hello",
        "Title": "Приветствие",
        "AboutScreen": "ТВП, Сенкель Я.В. Проект lab6-senkel-hello.",
        "BackgroundColor": "&HFFF4F7F2",
        "OpenScreenAnimation": "fade",
        "Scrollable": True,
        "ShowStatusBar": True,
        "TitleVisible": True,
        "$Components": [
            column,
            component("NameStore", "TinyDB", 2, 12),
            component("Notice", "Notifier", 5, 13),
            component("Speaker", "TextToSpeech", 5, 14, {"Language": "ru", "Country": "RUS"}),
        ],
    }


def screen2_properties():
    calc_row = component(
        "CalcRow",
        "HorizontalArrangement",
        4,
        20,
        {"AlignHorizontal": 3, "Width": -2},
        [
            component("AddButton", "Button", 6, 21, {"Text": "Сложить", "Width": -2, "BackgroundColor": "&HFF1B4332", "TextColor": "&HFFFFFFFF"}),
            component("SubButton", "Button", 6, 22, {"Text": "Вычесть", "Width": -2, "BackgroundColor": "&HFF2D6A4F", "TextColor": "&HFFFFFFFF"}),
        ],
    )
    column = component(
        "AboutColumn",
        "VerticalArrangement",
        4,
        15,
        {"AlignHorizontal": 3, "Width": -2},
        [
            component("SurnameLabel", "Label", 5, 16, {"Text": "Senkel", "FontBold": True, "FontSize": 20, "TextColor": "&HFF1B4332"}),
            component(
                "AboutLabel",
                "Label",
                5,
                17,
                {
                    "Text": "О приложении. Лабораторная 6, ТВП. Сенкель Ярослав, ИИ-241. Имя хранится на телефоне и читается при следующем запуске.",
                    "FontSize": 16,
                    "Width": -2,
                },
            ),
            component("BackButton", "Button", 6, 18, {"Text": "Назад", "Width": -2, "BackgroundColor": "&HFF081C15", "TextColor": "&HFFFFFFFF"}),
            component("CalcTitle", "Label", 5, 19, {"Text": "Калькулятор", "FontBold": True, "FontSize": 20}),
            component("NumA", "TextBox", 6, 23, {"Hint": "Число A", "NumbersOnly": True, "Width": -2}),
            component("NumB", "TextBox", 6, 24, {"Hint": "Число B", "NumbersOnly": True, "Width": -2}),
            calc_row,
            component("CalcResult", "Label", 5, 25, {"Text": "Здесь будет результат", "FontSize": 18}),
        ],
    )
    return {
        "$Name": "Screen2",
        "$Type": "Form",
        "$Version": "28",
        "Uuid": "0",
        "Title": "О приложении",
        "BackgroundColor": "&HFFF4F7F2",
        "Scrollable": True,
        "TitleVisible": True,
        "$Components": [column],
    }


def screen_web_properties():
    top = component(
        "WebTop",
        "HorizontalArrangement",
        4,
        31,
        {"AlignHorizontal": 3, "AlignVertical": 2, "Width": -2},
        [
            component("SurnameLabel", "Label", 5, 32, {"Text": "Senkel", "FontBold": True, "FontSize": 18, "TextColor": "&HFF1B4332"}),
            component("BackButton", "Button", 6, 33, {"Text": "Назад", "BackgroundColor": "&HFF081C15", "TextColor": "&HFFFFFFFF"}),
        ],
    )
    column = component(
        "WebColumn",
        "VerticalArrangement",
        4,
        30,
        {"AlignHorizontal": 3, "Width": -2, "Height": -2},
        [
            top,
            component(
                "SiteView",
                "WebViewer",
                8,
                34,
                {"HomeUrl": "https://www.grsu.by", "FollowLinks": True, "Width": -2, "Height": -2},
            ),
        ],
    )
    return {
        "$Name": "ScreenWeb",
        "$Type": "Form",
        "$Version": "28",
        "Uuid": "0",
        "Title": "Сайт ГрГУ",
        "BackgroundColor": "&HFFF4F7F2",
        "Scrollable": False,
        "TitleVisible": True,
        "$Components": [column],
    }


def greet_body():
    empty = if_else(
        is_empty(get_text("TextBox", "NameBox")),
        set_text("Label", "ResultLabel", text("Введите имя!")),
        seq(
            [
                set_text(
                    "Label",
                    "ResultLabel",
                    join([text("Привет, "), get_text("TextBox", "NameBox"), text("!")]),
                ),
                method("TinyDB", "NameStore", "StoreValue", [text("name"), get_text("TextBox", "NameBox")]),
                method("Notifier", "Notice", "ShowAlert", [get_text("Label", "ResultLabel")]),
                method("TextToSpeech", "Speaker", "Speak", [get_text("Label", "ResultLabel")]),
            ]
        ),
    )
    return empty


def init_body():
    saved = method("TinyDB", "NameStore", "GetValue", [text("name"), text("")])
    return if_else(
        logic_not(is_empty(saved)),
        seq(
            [
                set_text("TextBox", "NameBox", method("TinyDB", "NameStore", "GetValue", [text("name"), text("")])),
                set_text(
                    "Label",
                    "ResultLabel",
                    join(
                        [
                            text("С возвращением, "),
                            method("TinyDB", "NameStore", "GetValue", [text("name"), text("")]),
                            text("!"),
                        ]
                    ),
                ),
            ]
        ),
        set_text("Label", "ResultLabel", text("Здесь будет приветствие")),
    )


def speak_body():
    result = get_text("Label", "ResultLabel")
    not_ready = logic_or(
        logic_or(
            logic_eq(result, text("Здесь будет приветствие")),
            logic_eq(result, text("Введите имя!")),
        ),
        is_empty(get_text("TextBox", "NameBox")),
    )
    return if_else(
        not_ready,
        method("Notifier", "Notice", "ShowAlert", [text("Сначала введите имя и поздоровайтесь")]),
        method("TextToSpeech", "Speaker", "Speak", [result]),
    )


def calc_body(sign, phrase, operation):
    missing = logic_or(is_empty(get_text("TextBox", "NumA")), is_empty(get_text("TextBox", "NumB")))
    result = join([text(phrase), operation(get_text("TextBox", "NumA"), get_text("TextBox", "NumB"))])
    return if_else(
        missing,
        set_text("Label", "CalcResult", text("Введите оба числа")),
        set_text("Label", "CalcResult", result),
    )


def screen1_blocks():
    return screen_xml(
        [
            event("Form", "Screen1", "Initialize", init_body(), 20, 20),
            event("Button", "GreetButton", "Click", greet_body(), 20, 320),
            event("Button", "SpeakButton", "Click", speak_body(), 20, 760),
            event("Button", "AboutButton", "Click", open_screen("Screen2"), 20, 1040),
            event("Button", "SiteButton", "Click", open_screen("ScreenWeb"), 20, 1200),
        ]
    )


def screen2_blocks():
    return screen_xml(
        [
            event("Button", "AddButton", "Click", calc_body("+", "Сумма: ", math_add), 20, 20),
            event("Button", "SubButton", "Click", calc_body("-", "Разность: ", math_sub), 20, 360),
            event("Button", "BackButton", "Click", close_screen(), 20, 700),
        ]
    )


def screen_web_blocks():
    return screen_xml(
        [
            event(
                "Form",
                "ScreenWeb",
                "Initialize",
                method("WebViewer", "SiteView", "GoToUrl", [text("https://www.grsu.by")]),
                20,
                20,
            ),
            event("Button", "BackButton", "Click", close_screen(), 20, 220),
        ]
    )


def names_in(node, found):
    found.add(node["$Name"])
    for child in node.get("$Components", []):
        names_in(child, found)
    return found


def check_blocks(xml_text, allowed):
    root = ET.fromstring(xml_text)
    for field in root.iter("field"):
        if field.get("name") == "COMPONENT_SELECTOR" and field.text not in allowed:
            raise SystemExit("Неизвестный компонент в блоках: %s" % field.text)


def build():
    screens = {
        "Screen1": (screen1_properties(), screen1_blocks()),
        "Screen2": (screen2_properties(), screen2_blocks()),
        "ScreenWeb": (screen_web_properties(), screen_web_blocks()),
    }
    properties = "\n".join(
        [
            "main=%s" % MAIN,
            "name=lab6-senkel-hello",
            "assets=../assets",
            "source=../src",
            "build=../build",
            "versioncode=1",
            "versionname=1.0",
            "useslocation=false",
            "aname=Senkel Hello",
            "sizing=Responsive",
            "color.primary=&HFF1B4332",
            "color.primary.dark=&HFF081C15",
            "color.accent=&HFF95D5B2",
            "defaultfilescope=App",
            "actionbar=false",
            "theme=Classic",
            "",
        ]
    )
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(OUT, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("youngandroidproject/project.properties", properties)
        archive.writestr("assets/.nomedia", "")
        for screen, (props, blocks) in screens.items():
            allowed = names_in(props, set())
            check_blocks(blocks, allowed)
            json.loads(scm(props).split("$JSON\n", 1)[1].rsplit("\n|#", 1)[0])
            archive.writestr("%s/%s.scm" % (PACKAGE, screen), scm(props))
            archive.writestr("%s/%s.bky" % (PACKAGE, screen), blocks)
    print(OUT)


if __name__ == "__main__":
    build()
