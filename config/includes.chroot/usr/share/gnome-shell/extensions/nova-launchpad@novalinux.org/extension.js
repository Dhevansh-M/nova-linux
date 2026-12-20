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
            ['NOVA Apps', '/usr/local/bin/nova-apps'],
            ['Choose Web Browser…', '/usr/local/bin/nova-browser'],
            ['Check for Updates…', '/usr/local/bin/nova-update'],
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
            installItem.connect('activate', () => this._launchApp('/usr/local/bin/nova-install'));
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

        dialog._entryBox.insert_child_at_index(backBtn, 0);
        dialog._novaBackBtn = backBtn;
        const record = {dialog, btn: backBtn};
        this._buttons.add(record);
        backBtn.connect('destroy', () => {
            this._buttons?.delete(record);
            dialog._novaBackBtn = null;
        });
    }

    // Dash to Dock 100 exposes the visible items through Main.overview.dash.
    // Only react to pointer crossings. No frame timer or persistent polling.
    _zoomDock() {
        const icons = Main.overview.dash?.getAppIcons?.() ?? [];
        const index = this._interface.get_boolean('enable-animations') &&
            !Main.overview.visible ? icons.findIndex(item => item.hover) : -1;
        const next = new Map();
        if (index >= 0) {
            for (let i = Math.max(0, index - 1); i <= Math.min(icons.length - 1, index + 1); i++) {
                const actor = icons[i].icon;
                if (actor?.ease)
                    next.set(actor, i === index ? 1.28 : 1.10);
            }
        }
        for (const [actor, item] of this._zoomed) {
            if (next.has(actor))
                continue;
            actor.disconnect(item.signal);
            actor.ease({scale_x: 1, scale_y: 1, translation_y: 0, duration: 145,
                mode: Clutter.AnimationMode.EASE_OUT_QUAD});
            this._zoomed.delete(actor);
        }
        for (const [actor, scale] of next) {
            const prev = this._zoomed.get(actor);
            if (prev?.scale === scale)
                continue;
            const signal = prev?.signal ?? actor.connect('destroy', () => this._zoomed.delete(actor));
            this._zoomed.set(actor, {signal, scale});
            actor.set_pivot_point(0.5, 0.5);
            actor.ease({scale_x: scale, scale_y: scale, translation_y: scale > 1.1 ? -5 : -2,
                duration: 155, mode: Clutter.AnimationMode.EASE_OUT_QUAD});
        }
    }

    _queueZoom() {
        if (!this._idle)
            this._idle = GLib.idle_add(GLib.PRIORITY_DEFAULT_IDLE, () => {
                this._idle = 0;
                this._zoomDock();
                return GLib.SOURCE_REMOVE;
            });
    }

    enable() {
        this._zoomed = new Map();
        this._interface = new Gio.Settings({schema_id: 'org.gnome.desktop.interface'});
        this._animations = this._interface.connect('changed::enable-animations', () => this._queueZoom());
        this._crossing = global.stage.connect('captured-event', (_stage, event) => {
            const type = event.type();
            if (type === Clutter.EventType.ENTER || type === Clutter.EventType.LEAVE)
                this._queueZoom();
            return Clutter.EVENT_PROPAGATE;
        });
        this._overview = Main.overview.connect('showing', () => this._queueZoom());
        this._injectionManager = new InjectionManager();
        this._buttons = new Set();

        // 1. Add native macOS-style NOVA launcher/system button at top-left of panel
        this._menuButton = new NovaMenuButton();
        Main.panel.addToStatusArea('nova-top-menu', this._menuButton, 0, 'left');

        // 2. Add < Back button inside Launchpad AppFolderDialogs (on creation AND popup)
        const self = this;
        if (!AppDisplay.AppFolderDialog?.prototype?.popup)
            return;
        this._injectionManager.overrideMethod(
            AppDisplay.AppFolderDialog.prototype,
            '_addFolderNameEntry',
            originalMethod => {
                return function (...args) {
                    originalMethod?.apply(this, args);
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
        global.stage.disconnect(this._crossing);
        Main.overview.disconnect(this._overview);
        this._interface.disconnect(this._animations);
        this._interface = null;
        if (this._idle)
            GLib.Source.remove(this._idle);
        this._idle = 0;
        for (const [actor, item] of this._zoomed) {
            actor.disconnect(item.signal);
            actor.ease({scale_x: 1, scale_y: 1, translation_y: 0, duration: 0});
        }
        this._zoomed.clear();
        if (this._menuButton) {
            this._menuButton.destroy();
            this._menuButton = null;
        }
        this._injectionManager?.clear();
        this._injectionManager = null;
        if (this._buttons) {
            for (const {dialog, btn} of this._buttons) {
                if (btn && dialog?._novaBackBtn === btn) {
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
