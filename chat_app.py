import os
import flet as ft


def main(page: ft.Page):
  page.title = "MYCHAT - شات عالمي"
  page.theme_mode = ft.ThemeMode.DARK
  page.bgcolor = "#0b141a"
  page.padding = 15

  # تعيين أيقونة التطبيق في شريط المهام
  page.window.icon = "ico.png"

  # قائمة عرض الرسائل مع التمرير التلقائي
  chat_list = ft.ListView(
      expand=True,
      spacing=10,
      auto_scroll=True,
  )

  # حقل كتابة الرسالة
  msg_input = ft.TextField(
      hint_text="اكتب رسالتك هنا...",
      bgcolor="#202c33",
      border_color="transparent",
      border_radius=20,
      expand=True,
      color="white",
      on_submit=lambda e: send_message(e),
  )

  # استقبال الرسائل وعرضها كفقاعة محادثة
  def on_message(message: dict):
    is_me = message["user"] == page.session.get("username")

    bubble = ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    message["user"],
                    size=11,
                    color="#00a884" if not is_me else "#b3e5fc",
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(message["text"], size=15, color="white"),
            ],
            spacing=2,
            tight=True,
        ),
        bgcolor="#005c4b" if is_me else "#202c33",
        padding=ft.padding.symmetric(horizontal=14, vertical=8),
        border_radius=12,
    )

    row = ft.Row(
        [bubble],
        alignment=ft.MainAxisAlignment.END
        if is_me
        else ft.MainAxisAlignment.START,
    )
    chat_list.controls.append(row)
    page.update()

  page.pubsub.subscribe(on_message)

  # إرسال الرسالة
  def send_message(e):
    if msg_input.value.strip():
      page.pubsub.send_all(
          {"user": page.session.get("username"), "text": msg_input.value.strip()}
      )
      msg_input.value = ""
      page.update()

  # نافذة طلب الاسم عند الدخول
  user_input = ft.TextField(label="اكتب اسمك للدخول", autofocus=True)

  def join_chat(e):
    if user_input.value.strip():
      page.session.set("username", user_input.value.strip())
      welcome_dialog.open = False
      page.pubsub.send_all(
          {"user": "النظام", "text": f"انضم {user_input.value.strip()} للمحادثة"}
      )
      page.update()

  welcome_dialog = ft.AlertDialog(
      modal=True,
      title=ft.Text("أهلاً بك في MYCHAT"),
      content=user_input,
      actions=[ft.ElevatedButton("دخول", on_click=join_chat, bgcolor="#00a884")],
  )

  bottom_bar = ft.Row([
      msg_input,
      ft.IconButton(
          icon=ft.Icons.SEND_ROUNDED,
          icon_color="#00a884",
          icon_size=30,
          on_click=send_message,
      ),
  ])

  page.add(
      ft.Container(
          content=ft.Text(
              "غرفة المحادثة المباشرة", size=18, weight=ft.FontWeight.BOLD
          ),
          padding=ft.padding.only(bottom=10),
      ),
      chat_list,
      bottom_bar,
  )

  page.overlay.append(welcome_dialog)
  welcome_dialog.open = True
  page.update()


# تشغيل التطبيق كسيرفر ويب وتطبيق متعدد المنصات
if __name__ == "__main__":
  port = int(os.environ.get("PORT", 8550))
  ft.app(
      target=main,
      view=ft.AppView.WEB_BROWSER,
      host="0.0.0.0",
      port=port,
      assets_dir=".",
  )
