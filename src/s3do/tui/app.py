from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Footer, Header, Label, ListItem, ListView, Static

from s3do.config import DATABASE_PATH
from s3do.core.libraries import LibraryManager

class S3DOApp(App):
    TITLE = "S3DO — Swan Smart Storage Organizer"
    SUB_TITLE = "Multi-Library Explorer"

    CSS = """
    #main { height: 1fr; }
    #libraries { width: 28%; border: solid $accent; }
    #items { width: 36%; border: solid $accent; }
    #details { width: 36%; border: solid $accent; padding: 1 2; }
    .pane-title { text-style: bold; padding: 0 1; }
    """

    BINDINGS = [("q", "quit", "Quit"), ("r", "refresh", "Refresh")]

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal(id="main"):
            yield ListView(id="libraries")
            with ListView(id="items"):
                yield ListItem(Label("Select a library", classes="pane-title"))
            yield Static("Select a library to view details.", id="details")
        yield Footer()

    def on_mount(self) -> None:
        self.load_libraries()

    def load_libraries(self) -> None:
        view = self.query_one("#libraries", ListView)
        view.clear()
        view.append(ListItem(Label("Libraries", classes="pane-title")))

        libraries = LibraryManager(DATABASE_PATH).list()
        if not libraries:
            view.append(ListItem(Label("No libraries registered")))
            return

        for library in libraries:
            item = ListItem(Label(f"{library.name}  [{library.profile}]"))
            item.library = library
            view.append(item)

    def on_list_view_selected(self, event: ListView.Selected) -> None:
        library = getattr(event.item, "library", None)
        if library is None:
            return

        self.query_one("#details", Static).update(
            f"[b]{library.name}[/b]\n\n"
            f"Profile: {library.profile}\n"
            f"Path: {library.path}\n"
            f"Status: {'Enabled' if library.enabled else 'Disabled'}"
        )

    def action_refresh(self) -> None:
        self.load_libraries()

def main() -> None:
    S3DOApp().run()

if __name__ == "__main__":
    main()
