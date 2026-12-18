import Clutter from 'gi://Clutter';
import St from 'gi://St';
import * as AppDisplay from 'resource:///org/gnome/shell/ui/appDisplay.js';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';

export default class NovaLaunchpadExtension extends Extension {
    enable() {
        this._injectionManager = new InjectionManager();
        this._bars = new Set();
        const bars = this._bars;

        this._injectionManager.overrideMethod(
            AppDisplay.AppFolderDialog.prototype,
            'popup',
            originalMethod => {
                return function (...args) {
                    if (!this._novaBackBar && this._viewBox) {
                        const topBar = new St.BoxLayout({
                            x_expand: true,
                            x_align: Clutter.ActorAlign.START,
                            style: 'padding: 10px 14px 2px 14px;',
                        });
                        const backBtn = new St.Button({
                            style_class: 'button',
                            can_focus: true,
                            reactive: true,
                            style: 'padding: 5px 12px; border-radius: 999px; background-color: rgba(255,255,255,0.16); color: #ffffff; font-weight: 600;',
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
                        topBar.add_child(backBtn);
                        this._viewBox.insert_child_at_index(topBar, 0);
                        this._novaBackBar = topBar;
                        bars.add({dialog: this, bar: topBar});
                    }
                    return originalMethod.apply(this, args);
                };
            }
        );
    }

    disable() {
        this._injectionManager?.clear();
        this._injectionManager = null;
        if (this._bars) {
            for (const {dialog, bar} of this._bars) {
                if (bar && !bar.is_destroyed) {
                    bar.destroy();
                }
                if (dialog) {
                    dialog._novaBackBar = null;
                }
            }
            this._bars.clear();
            this._bars = null;
        }
    }
}
