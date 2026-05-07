#!/usr/bin/env python3

"""
Description goes here...
Version: 1.0
Python 3.12+
Date created: September 06th, 2025
Date modified: November 18th, 2025
"""

import gi

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk  # type: ignore

from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Arcanum")
        self.set_default_size(600, 300)

        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.set_child(vbox)

        # Add button to open file chooser dialog
        button = Gtk.Button(label="Select file")
        button.set_size_request(100, 50)
        button.set_halign(Gtk.Align.CENTER)
        button.set_valign(Gtk.Align.CENTER)
        button.set_margin_top(20)
        button.connect("clicked", self.on_button_clicked)
        vbox.append(button)

        # Add Label to show selected file
        file_label = Gtk.Label()
        self.file_label = file_label
        vbox.append(file_label)

        # This HBox will contain the Label
        hbox_key = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        key_label = Gtk.Label(label="Enter secret key:")
        hbox_key.append(key_label)

        # This is the Entry for the secret key
        self.key_entry = Gtk.Entry()
        self.key_entry.set_placeholder_text("Secret key")

        # This HBox will contain the Entry only
        hbox_key = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=6)
        hbox_key.set_margin_start(20)
        hbox_key.set_margin_end(20)

        # Add Entry to HBox
        self.key_entry.set_hexpand(True)
        hbox_key.append(self.key_entry)

        # Add HBox to the main VBox
        hbox_key.set_hexpand(False)  # entspricht False im pack_start
        vbox.append(hbox_key)

        # Add HBox for Encrypt and Decrypt buttons
        hbox_buttons = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)

        # Add Encrypt and Decrypt buttons
        self.encrypt_button = Gtk.Button(label="Encrypt")
        self.encrypt_button.set_size_request(-1, 50)
        self.encrypt_button.connect("clicked", self.on_encrypt_clicked)
        self.encrypt_button.set_sensitive(False)

        self.decrypt_button = Gtk.Button(label="Decrypt")
        self.decrypt_button.set_size_request(-1, 50)
        self.decrypt_button.connect("clicked", self.on_decrypt_clicked)
        self.decrypt_button.set_sensitive(False)

        hbox_buttons.set_margin_start(20)
        hbox_buttons.set_margin_end(20)

        self.encrypt_button.set_hexpand(True)
        self.decrypt_button.set_hexpand(True)

        hbox_buttons.append(self.encrypt_button)
        hbox_buttons.append(self.decrypt_button)

        vbox.append(hbox_buttons)

        self.selected_file = None

    def on_button_clicked(self, button):

        dialog = Gtk.FileChooserDialog(
            title="Select a file",
            transient_for=self,
            action=Gtk.FileChooserAction.OPEN,
        )

        dialog.add_buttons(
            "Cancel", Gtk.ResponseType.CANCEL, "Open", Gtk.ResponseType.OK
        )

        filter_text = Gtk.FileFilter()
        filter_text.set_name("Text files")
        filter_text.add_mime_type("text/plain")
        dialog.add_filter(filter_text)

        filter_enc = Gtk.FileFilter()
        filter_enc.set_name("Encrypted files")
        filter_enc.add_pattern("*.enc")
        dialog.add_filter(filter_enc)

        dialog.connect("response", self.on_response)

        dialog.show()

    def on_response(self, dialog, response):
        if response == Gtk.ResponseType.OK:
            file = dialog.get_file()
            if file is not None:
                selected_file = file.get_path()
                self.selected_file = selected_file
                self.file_label.set_label(f"Selected file: {self.selected_file}")

                self.encrypt_button.set_sensitive(True)
                self.decrypt_button.set_sensitive(True)
        elif response == Gtk.ResponseType.CANCEL:
            print("Dialog canceled")

        dialog.destroy()

    def on_encrypt_clicked(self, widget):
        if self.selected_file:
            key = self.get_key()
            if key is None:
                return

            with open(self.selected_file, "rb") as f:
                data = f.read()
            key = self.get_key()
            iv = get_random_bytes(16)
            cipher = AES.new(key, AES.MODE_CFB, IV=iv)  # type: ignore
            encrypted_data = iv + cipher.encrypt(data)

            # Append `.enc` so you can identify encrypted files
            enc_file_path = self.selected_file + ".enc"
            with open(enc_file_path, "wb") as f:
                f.write(encrypted_data)
            self.file_label.set_label(f"File encrypted: {enc_file_path}")

    def on_decrypt_clicked(self, widget):
        if self.selected_file and self.selected_file.endswith(".enc"):
            key = self.get_key()
            if key is None:
                return

            with open(self.selected_file, "rb") as f:
                encrypted_data = f.read()
            key = self.get_key()
            iv = encrypted_data[:16]
            cipher = AES.new(key, AES.MODE_CFB, IV=iv)  # type: ignore
            decrypted_data = cipher.decrypt(encrypted_data[16:])

            # Remove `.enc` extension to get the original filename
            dec_file_path = self.selected_file.rsplit(".enc", 1)[0]
            with open(dec_file_path, "wb") as f:
                f.write(decrypted_data)
            self.file_label.set_label(f"File decrypted: {dec_file_path}")

    def get_key(self):
        password = self.key_entry.get_text()
        if not password:
            dialog = Gtk.Window(
                transient_for=self,  # parent window
                modal=True,
                title="Missing Secret Key",
            )
            dialog.set_default_size(300, 100)

            vbox = Gtk.Box(
                orientation=Gtk.Orientation.VERTICAL,
                spacing=10,
                margin_top=10,
                margin_bottom=10,
                margin_start=10,
                margin_end=10,
            )
            dialog.set_child(vbox)

            label = Gtk.Label(
                label="Please enter a secret key before continuing the operation."
            )
            label.set_wrap(True)
            vbox.append(label)

            ok_button = Gtk.Button(label="OK")
            ok_button.set_halign(Gtk.Align.CENTER)
            ok_button.connect("clicked", lambda w: dialog.destroy())
            vbox.append(ok_button)

            dialog.show()

            return None

        salt = b"StaticSalt"
        return PBKDF2(password, salt, dkLen=32)


class MyApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id="de.nicefield.Arcana")

    def do_activate(self):
        win = MainWindow(self)
        win.present()
