import Clutter from 'gi://Clutter';
import St from 'gi://St';
import * as AppDisplay from 'resource:///org/gnome/shell/ui/appDisplay.js';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class NovaLaunchpadExtension extends Extension {
    enable() {
        this._injectionManager = new InjectionManager();
        this._buttons = new Set();
        const buttons = this._buttons;

        this._injectionManager.overrideMethod(
            AppDisplay.AppFolderDialog.prototype,
            '_addFolderNameEntry',
            originalMethod => {
                return function (...args) {
                    originalMethod.apply(this, args);
                    if (!this._novaBackBtn && this._entryBox) {
                        const backBtn = new St.Button({
                            style_class: 'button',
                            can_focus: true,
                            reactive: true,
                            y_align: Clutter.ActorAlign.CENTER,
                            style: 'padding: 4px 12px; margin-right: 8px; border-radius: 999px; background-color: rgba(255,255,255,0.18); color: #ffffff; font-weight: 600;',
                        });
                        const content = new St.BoxLayout({spacing: 6});
                        content.add_child(new St.Icon({
                            icon_name: 'go-previous-symbolic',
                            icon_size: 14,
                        }));
                        content.add_child(new St.Label({
                            text: 'Back',
                            y_align: Clutter.ActorAlign.CENTER,
                        }));
                        backBtn.set_child(content);
                        backBtn.connect('clicked', () => this.popdown());

                        // Replace the left-side ghost spacer (index 0) with the Back button
                        const first = this._entryBox.get_first_child();
                        if (first) {
                            this._entryBox.remove_child(first);
                        }
                        this._entryBox.insert_child_at_index(backBtn, 0);
                        this._novaBackBtn = backBtn;
                        buttons.add({dialog: this, btn: backBtn});
                    }
                };
            }
        );
    }

    disable() {
        this._injectionManager?.clear();
        this._injectionManager = null;
        if (this._buttons) {
            for (const {dialog, btn} of this._buttons) {
                if (btn && !btn.is_destroyed) {
                    btn.destroy();
                }
                if (dialog) {
                    dialog._novaBackBtn = null;
                }
            }
            this._buttons.clear();
            this._buttons = null;
        }
    }
}
