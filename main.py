import random
import flet as ft

CATEGORIES = {
    "أكل": {
        "words": ["كشري", "بيتزا", "برجر", "شاورما", "محشي"],
        "image": "https://images.unsplash.com/photo-1504674900247-0877df9cc836?w=400",
        "icon": ft.Icons.RESTAURANT,
    },
    "لبس": {
        "words": ["تيشيرت", "بدلة", "جاكيت", "عباية", "هودي"],
        "image": "https://images.unsplash.com/photo-1489987707025-afc232f7ea0f?w=400",
        "icon": ft.Icons.CHECKROOM,
    },
    "مستشفيات": {
        "words": ["طوارئ", "أشعة", "عمليات", "صيدلية", "عناية"],
        "image": "https://images.unsplash.com/photo-1519494026892-80bbd2d6fd0d?w=400",
        "icon": ft.Icons.LOCAL_HOSPITAL,
    },
    "مباني": {
        "words": ["برج", "ناطحة سحاب", "مسجد", "مكتبة", "متحف"],
        "image": "https://images.unsplash.com/photo-1486406146926-c627a92ad1ab?w=400",
        "icon": ft.Icons.APARTMENT,
    },
    "كرة قدم": {
        "words": ["ديربي", "ركلات ترجيح", "تسلل", "كأس العالم", "ملعب"],
        "image": "https://images.unsplash.com/photo-1574629810360-7efbbe195018?w=400",
        "icon": ft.Icons.SPORTS_SOCCER,
    },
    "لعيبة": {
        "words": ["ميسي", "رونالدو", "محمد صلاح", "مبابي", "هالاند"],
        "image": "https://images.unsplash.com/photo-1517466787929-bc90951d0974?w=400",
        "icon": ft.Icons.PERSON,
    },
}

DARES_AND_QUESTIONS = [
    "بتحب مين في القعدة أكتر واحد ولماذا؟",
    "احكِ موقف محرج حصل لك ومحدش يعرفه.",
    "لو هتطرد لاعب من القعدة الجولة الجاية هيكون مين؟",
    "حكم: قلّد صوت معلق رياضي لمدة 20 ثانية.",
    "حكم: اعرض آخر صورة في معرض هاتفك (أو اشرحها بصدق).",
    "إيه أكتر كدبة قلتها في آخر أسبوع؟",
]

SPY_WIN_POINTS = 100


def main(page: ft.Page):
    page.title = "من هو الجاسوس"
    page.rtl = True
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#F8FAFC"
    page.scroll = ft.ScrollMode.AUTO

    state = {
        "selected_cats": ["أكل", "كرة قدم"],
        "players": [],  # {"name": str, "score": int}
        "spy_idx": 0,
        "secret_cat": "",
        "secret_word": "",
        "pass_idx": 0,
        "show_role": False,
        "champion_idx": None,
        "loser_picks": [],
        "current_dare": random.choice(DARES_AND_QUESTIONS),
    }

    page.appbar = ft.AppBar(
        title=ft.Text("🕵️ من هو الجاسوس", weight=ft.FontWeight.BOLD, color="#0F172A"),
        bgcolor="#FFFFFF",
        center_title=True,
    )

    def make_button(label: str, on_click, bg: str = "#2563EB", fg: str = "#FFFFFF"):
        return ft.ElevatedButton(
            content=ft.Text(label, weight=ft.FontWeight.BOLD, color=fg),
            bgcolor=bg,
            on_click=on_click,
            height=46,
        )

    def category_card(cat: str):
        info = CATEGORIES[cat]
        active = cat in state["selected_cats"]

        def toggle(e, c=cat):
            if c in state["selected_cats"] and len(state["selected_cats"]) > 1:
                state["selected_cats"].remove(c)
            elif c not in state["selected_cats"]:
                state["selected_cats"].append(c)
            render_setup()

        return ft.Container(
            width=190,
            padding=10,
            border_radius=14,
            bgcolor="#FFFFFF",
            border=ft.Border.all(2, "#2563EB" if active else "#CBD5E1"),
            on_click=toggle,
            content=ft.Column(
                controls=[
                    ft.Container(
                        border_radius=10,
                        content=ft.Image(
                            src=info["image"],
                            height=95,
                            width=170,
                            fit=ft.BoxFit.COVER,
                            error_content=ft.Container(
                                height=95,
                                alignment=ft.Alignment.CENTER,
                                bgcolor="#E2E8F0",
                                content=ft.Icon(info["icon"], size=36, color="#334155"),
                            ),
                        ),
                    ),
                    ft.Row(
                        controls=[
                            ft.Text(cat, weight=ft.FontWeight.BOLD, color="#0F172A"),
                            ft.Icon(
                                ft.Icons.CHECK_CIRCLE if active else ft.Icons.RADIO_BUTTON_UNCHECKED,
                                color="#2563EB" if active else "#94A3B8",
                                size=18,
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                ],
                spacing=8,
            ),
        )

    def render_setup():
        page.controls.clear()
        names_input = ft.TextField(
            label="أسماء اللاعبين (افصل بينهم بفاصلة أو سطر)",
            multiline=True,
            min_lines=3,
            bgcolor="#FFFFFF",
            value="\n".join(p["name"] for p in state["players"]) or "أحمد\nسارة\nعمر\nمنى",
        )
        err = ft.Text("", color="#DC2626")

        def start_game(e):
            raw = names_input.value.replace("،", ",").replace("\n", ",")
            names = [n.strip() for n in raw.split(",") if n.strip()]
            if len(names) < 3:
                err.value = "أدخل 3 لاعبين على الأقل."
                page.update()
                return
            state["players"] = [{"name": n, "score": 0} for n in names]
            state["champion_idx"] = None
            start_round()

        page.add(
            ft.Container(
                alignment=ft.Alignment.CENTER,
                padding=20,
                content=ft.Column(
                    controls=[
                        ft.Text("اختر الخانات", size=22, weight=ft.FontWeight.BOLD, color="#0F172A"),
                        ft.Row(wrap=True,controls=[category_card(c) for c in CATEGORIES], spacing=12, run_spacing=12),
                        names_input,
                        err,
                        make_button("بدء اللعب", start_game, bg="#16A34A"),
                    ],
                    spacing=14,
                    horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                ),
            )
        )
        page.update()

    def start_round():
        cat = random.choice(state["selected_cats"])
        state["secret_cat"] = cat
        state["secret_word"] = random.choice(CATEGORIES[cat]["words"])
        state["spy_idx"] = random.randrange(len(state["players"]))
        state["pass_idx"] = 0
        state["show_role"] = False
        render_pass()

    def render_pass():
        page.controls.clear()
        idx = state["pass_idx"]
        player = state["players"][idx]
        is_spy = idx == state["spy_idx"]

        role_box = (
            ft.Text("أنت الجاسوس! حاول ألا تنكشف.", size=22, weight=ft.FontWeight.BOLD, color="#DC2626")
            if is_spy
            else ft.Column(
                controls=[
                    ft.Text(f"الخانة: {state['secret_cat']}", color="#475569"),
                    ft.Text(state["secret_word"], size=26, weight=ft.FontWeight.BOLD, color="#15803D"),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            )
        )

        def reveal(e):
            state["show_role"] = True
            render_pass()

        def next_player(e):
            state["show_role"] = False
            if idx + 1 < len(state["players"]):
                state["pass_idx"] += 1
                render_pass()
            else:
                render_round_result()

        page.add(
            ft.Container(
                alignment=ft.Alignment.CENTER,
                padding=20,
                content=ft.Container(
                    bgcolor="#FFFFFF",
                    border_radius=16,
                    padding=24,
                    border=ft.Border.all(1, "#E2E8F0"),
                    content=ft.Column(
                        controls=[
                            ft.Text(f"مرّر الجهاز إلى: {player['name']}", size=22, weight=ft.FontWeight.BOLD, color="#0F172A"),
                            ft.Container(
                                bgcolor="#F1F5F9",
                                border_radius=12,
                                padding=24,
                                alignment=ft.Alignment.CENTER,
                                content=role_box if state["show_role"] else ft.Text("اضغط لإظهار دورك", color="#334155"),
                            ),
                            make_button("إظهار دوري", reveal, bg="#DC2626")
                            if not state["show_role"]
                            else make_button("إخفاء وتمرير", next_player, bg="#16A34A"),
                        ],
                        spacing=14,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    ),
                ),
            )
        )
        page.update()

    def render_round_result():
        page.controls.clear()

        def spy_escaped(e):
            spy_idx = state["spy_idx"]
            state["players"][spy_idx]["score"] += SPY_WIN_POINTS
            state["champion_idx"] = spy_idx
            pick_losers(False)
            state["current_dare"] = random.choice(DARES_AND_QUESTIONS)
            render_winner()

        def spy_caught(e):
            for i, p in enumerate(state["players"]):
                if i != state["spy_idx"]:
                    p["score"] += SPY_WIN_POINTS
            start_round()

        board = [
            ft.Row(
                controls=[
                    ft.Text(p["name"], weight=ft.FontWeight.BOLD, color="#0F172A"),
                    ft.Text(f"نقاط: {p['score']}", color="#2563EB"),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            )
            for p in state["players"]
        ]

        page.add(
            ft.Container(
                alignment=ft.Alignment.CENTER,
                padding=20,
                content=ft.Container(
                    bgcolor="#FFFFFF",
                    border_radius=16,
                    padding=22,
                    border=ft.Border.all(1, "#E2E8F0"),
                    content=ft.Column(
                        controls=[
                            ft.Text("نتيجة الجولة والنقاش", size=22, weight=ft.FontWeight.BOLD, color="#0F172A"),
                            ft.Text(
                                f"الجاسوس كان: {state['players'][state['spy_idx']]['name']} — الكلمة: {state['secret_word']}",
                                color="#475569",
                            ),
                            *board,
                            make_button("الجاسوس لم يُكتشف (+100 وفوز فوري)", spy_escaped, bg="#DC2626"),
                            make_button("تم كشف الجاسوس (+100 للبقية)", spy_caught, bg="#16A34A"),
                            make_button("بدء لعب جديد من البداية (تصفير)", reset_all, bg="#475569"),
                        ],
                        spacing=12,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    ),
                ),
            )
        )
        page.update()

    def pick_losers(two_players: bool = False):
        losers = [p["name"] for i, p in enumerate(state["players"]) if i != state["champion_idx"]]
        k = 2 if (two_players and len(losers) >= 2) else 1
        state["loser_picks"] = random.sample(losers, k=k) if losers else []

    def render_winner():
        page.controls.clear()
        if not state["loser_picks"]:
            pick_losers(False)
        champion = state["players"][state["champion_idx"]]

        def roll_loser(two: bool):
            pick_losers(two)
            render_winner()

        def roll_question(e):
            state["current_dare"] = random.choice(DARES_AND_QUESTIONS)
            render_winner()

        page.add(
            ft.Container(
                alignment=ft.Alignment.CENTER,
                padding=20,
                content=ft.Container(
                    bgcolor="#FFFFFF",
                    border_radius=16,
                    padding=24,
                    border=ft.Border.all(2, "#16A34A"),
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                f"🏆 الفائز: {champion['name']} ({champion['score']} نقطة)",
                                size=24,
                                weight=ft.FontWeight.BOLD,
                                color="#15803D",
                            ),
                            ft.Text(
                                f"المختار للحكم/السؤال: {' و '.join(state['loser_picks'])}",
                                size=18,
                                weight=ft.FontWeight.BOLD,
                                color="#DC2626",
                            ),
                            ft.Container(
                                bgcolor="#FEF3C7",
                                padding=16,
                                border_radius=12,
                                content=ft.Text(state["current_dare"], size=18, color="#0F172A"),
                            ),
                            ft.Row(
                                controls=[
                                    make_button("اختيار لاعب خاسر", lambda e: roll_loser(False), bg="#2563EB"),
                                    make_button("اختيار لاعبين خاسرين", lambda e: roll_loser(True), bg="#7C3AED"),
                                ],
                                wrap=True,
                                spacing=10,
                            ),
                            make_button("تغيير السؤال / الحكم", roll_question, bg="#D97706"),
                            make_button("بدء لعب جديد من البداية (تصفير النقاط)", reset_all, bg="#0F172A"),
                        ],
                        spacing=14,
                        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
                    ),
                ),
            )
        )
        page.update()

    def reset_all(e=None):
        for p in state["players"]:
            p["score"] = 0
        state["champion_idx"] = None
        state["loser_picks"] = []
        render_setup()

    render_setup()


if __name__ == "__main__":
    ft.app(target=main)