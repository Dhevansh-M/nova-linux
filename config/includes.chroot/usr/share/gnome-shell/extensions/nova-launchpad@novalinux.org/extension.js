import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GObject from 'gi://GObject';
import St from 'gi://St';

import * as AppDisplay from 'resource:///org/gnome/shell/ui/appDisplay.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import * as SystemActions from 'resource:///org/gnome/shell/misc/systemActions.js';
import {Extension, InjectionManager} from 'resource:///org/gnome/shell/extensions/extension.js';

const NovaMenuButton = GObject.registerClass(
class NovaMenuButton extends PanelMenu.Button {
    _init() {
        super._init(0.0, 'NOVA Menu');

        const box = new St.BoxLayout({
            style_class: 'panel-status-menu-box',
            style: 'spacing: 6px;',
        });

        let icon;
        const iconFile = Gio.File.new_for_path('/usr/share/pixmaps/nova-launcher.png');
        if (iconFile.query_exists(null)) {
            icon = new St.Icon({
                gicon: new Gio.FileIcon({file: iconFile}),
                icon_size: 16,
                style_class: 'system-status-icon',
            });
        } else {
            icon = new St.Icon({
                icon_name: 'view-app-grid-symbolic',
                style_class: 'system-status-icon',
            });
        }

        const label = new St.Label({
            text: 'NOVA',
            y_align: Clutter.ActorAlign.CENTER,
            style: 'font-weight: 700;',
        });

        box.add_child(icon);
        box.add_child(label);
        this.add_child(box);

        this._buildMenu();
    }

    _launchApp(cmd) {
        this.menu.close();
        try {
            GLib.spawn_command_line_async(cmd);
        } catch (e) {
            logError(e, `Failed to launch ${cmd}`);
        }
    }

    _buildMenu() {
        const launchpadItem = new PopupMenu.PopupMenuItem('Launchpad (All Apps)');
        launchpadItem.connect('activate', () => {
            this.menu.close();
            if (Main.overview.visible) {
                Main.overview.hide();
            } else {
                Main.overview.showApps();
            }
        });
        this.menu.addMenuItem(launchpadItem);

        const overviewItem = new PopupMenu.PopupMenuItem('Workspaces & Overview');
        overviewItem.connect('activate', () => {
            this.menu.close();
            Main.overview.toggle();
        });
        this.menu.addMenuItem(overviewItem);

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        const apps = [
            ['System Settings', 'gnome-control-center'],
            ['Files', 'nautilus'],
            ['Terminal', 'kgx'],
            ['Software Manager', 'synaptic-pkexec'],
            ['NOVA Welcome', '/usr/local/bin/nova-welcome'],
        ];
        for (const [title, cmd] of apps) {
            const item = new PopupMenu.PopupMenuItem(title);
            item.connect('activate', () => this._launchApp(cmd));
            this.menu.addMenuItem(item);
        }

        if (GLib.file_test('/run/live/medium', GLib.FileTest.EXISTS)) {
            const installItem = new PopupMenu.PopupMenuItem('Install NOVA Linux...');
            installItem.connect('activate', () => this._launchApp('calamares-install-debian'));
            this.menu.addMenuItem(installItem);
        }

        this.menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());

        const sysActions = SystemActions.getDefault();
        const lockItem = new PopupMenu.PopupMenuItem('Lock Screen');
        lockItem.connect('activate', () => {
            this.menu.close();
            sysActions.activateLockScreen();
        });
        this.menu.addMenuItem(lockItem);

        const logoutItem = new PopupMenu.PopupMenuItem('Log Out...');
        logoutItem.connect('activate', () => {
            this.menu.close();
            sysActions.activateLogout();
        });
        this.menu.addMenuItem(logoutItem);

        const restartItem = new PopupMenu.PopupMenuItem('Restart...');
        restartItem.connect('activate', () => {
            this.menu.close();
            sysActions.activateRestart();
        });
        this.menu.addMenuItem(restartItem);

        const powerItem = new PopupMenu.PopupMenuItem('Shut Down...');
        powerItem.connect('activate', () => {
            this.menu.close();
            sysActions.activatePowerOff();
        });
        this.menu.addMenuItem(powerItem);
    }
});

export default class NovaLaunchpadExtension extends Extension {
    _ensureBackButton(dialog) {
        if (!dialog || dialog._novaBackBtn || !dialog._entryBox)
            return;

        const backBtn = new St.Button({
            style_class: 'button',
            can_focus: true,
            reactive: true,
            y_align: Clutter.ActorAlign.CENTER,
            style: 'padding: 4px 12px; margin-right: 8px; border-radius: 999px; background-color: rgba(255,255,255,0.22); color: #ffffff; font-weight: 600;',
        });

        const content = new St.BoxLayout({style: 'spacing: 6px;'});
        content.add_child(new St.Icon({
            icon_name: 'go-previous-symbolic',
            icon_size: 14,
        }));
        content.add_child(new St.Label({
            text: 'Back',
            y_align: Clutter.ActorAlign.CENTER,
        }));
        backBtn.set_child(content);
        backBtn.connect('clicked', () => dialog.popdown());

        const first = dialog._entryBox.get_first_child();
        if (first && !(first instanceof St.Button)) {
            dialog._entryBox.remove_child(first);
        }
        dialog._entryBox.insert_child_at_index(backBtn, 0);
        dialog._novaBackBtn = backBtn;
        this._buttons.add({dialog, btn: backBtn});
    }

    enable() {
        this._injectionManager = new InjectionManager();
        this._buttons = new Set();

        // 1. Add native macOS-style NOVA launcher/system button at top-left of panel
        this._menuButton = new NovaMenuButton();
        Main.panel.addToStatusArea('nova-top-menu', this._menuButton, 0, 'left');

        // 2. Add < Back button inside Launchpad AppFolderDialogs (on creation AND popup)
        const self = this;
        this._injectionManager.overrideMethod(
            AppDisplay.AppFolderDialog.prototype,
            '_addFolderNameEntry',
            originalMethod => {
                return function (...args) {
                    originalMethod.apply(this, args);
                    self._ensureBackButton(this);
                };
            }
        );
        this._injectionManager.overrideMethod(
            AppDisplay.AppFolderDialog.prototype,
            'popup',
            originalMethod => {
                return function (...args) {
                    self._ensureBackButton(this);
                    return originalMethod.apply(this, args);
                };
            }
        );
    }

    disable() {
        if (this._menuButton) {
            this._menuButton.destroy();
            this._menuButton = null;
        }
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
