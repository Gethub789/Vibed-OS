import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCore

import org.kde.kirigami as Kirigami
import org.kde.plasma.plasmoid
import org.kde.plasma.workspace.trianglemousefilter
import org.kde.plasma.private.taskmanager as TaskManagerApplet
import org.kde.taskmanager as TaskManager

PlasmoidItem {
    id: root

    property real pointerX: -1

    preferredRepresentation: fullRepresentation
    Layout.minimumWidth: dockRow.implicitWidth + 16
    Layout.preferredWidth: dockRow.implicitWidth + 16
    Layout.minimumHeight: Plasmoid.configuration.panelHeight
    Layout.preferredHeight: Plasmoid.configuration.panelHeight

    TaskManager.TasksModel {
        id: dockTasks

        sortMode: TaskManager.TasksModel.SortManual
        groupMode: TaskManager.TasksModel.GroupApplications
        separateLaunchers: true
        hideActivatedLaunchers: false
        launchInPlace: true
        taskReorderingEnabled: true
        filterByVirtualDesktop: false
        filterByScreen: false
        filterByActivity: false

        onLauncherListChanged: Plasmoid.configuration.launchers = launcherList

        Component.onCompleted: launcherList = Plasmoid.configuration.launchers
    }

    Connections {
        target: Plasmoid.configuration

        function onLaunchersChanged() {
            dockTasks.launcherList = Plasmoid.configuration.launchers;
        }
    }

    readonly property TaskManagerApplet.Backend backend: TaskManagerApplet.Backend {}

    MouseHandler {
        anchors.fill: dockRow
        target: dockRow

        onUrlsDropped: function(urls) {
            if (!urls.every(url => backend.isApplication(url))) {
                return;
            }

            urls.forEach(url => {
                if (dockTasks.launcherPosition(url) >= 0) {
                    return;
                }
                if (!dockTasks.requestAddLauncher(url)) {
                    console.warn("Unable to add dock launcher:", url);
                }
            });
        }
    }

    function scaleFor(index) {
        if (pointerX < 0) {
            return 1;
        }

        const iconSize = Plasmoid.configuration.iconSize;
        const iconGap = Plasmoid.configuration.iconGap;
        const radius = iconSize * 3;
        const center = index * (iconSize + iconGap) + iconSize / 2;
        const distance = Math.abs(pointerX - center);

        if (distance >= radius) {
            return 1;
        }

        const falloff = (1 + Math.cos(Math.PI * distance / radius)) / 2;
        return 1 + (Plasmoid.configuration.magnification - 1) * falloff;
    }

    Row {
        id: dockRow

        anchors.horizontalCenter: parent.horizontalCenter
        anchors.verticalCenter: parent.verticalCenter
        anchors.verticalCenterOffset: -Plasmoid.configuration.bottomOffset
        height: parent.height
        spacing: Plasmoid.configuration.iconGap

        Repeater {
            id: taskRepeater

            model: dockTasks

            delegate: Item {
                id: dockItem

                required property var model
                required property int index

                readonly property real scaleFactor: root.scaleFor(index)

                width: Plasmoid.configuration.iconSize * scaleFactor
                height: Plasmoid.configuration.iconSize * scaleFactor
                y: (parent.height - height) / 2
                transformOrigin: Item.Bottom

                Component.onCompleted: {
                    if (model.IsStartup && !Plasmoid.configuration.reduceMotion) {
                        launchBounce.start();
                    }
                }

                Drag.active: dragHandler.active
                Drag.source: dockItem
                Drag.hotSpot.x: width / 2
                Drag.hotSpot.y: height / 2

                Behavior on width {
                    NumberAnimation {
                        duration: 220
                        easing.type: Easing.OutCubic
                    }
                }
                Behavior on height {
                    NumberAnimation {
                        duration: 220
                        easing.type: Easing.OutCubic
                    }
                }
                SequentialAnimation {
                    id: launchBounce

                    NumberAnimation {
                        target: dockItem
                        property: "scale"
                        to: 1.24
                        duration: 150
                        easing.type: Easing.OutCubic
                    }
                    NumberAnimation {
                        target: dockItem
                        property: "scale"
                        to: 1
                        duration: 280
                        easing.type: Easing.OutBounce
                    }
                }

                Kirigami.Icon {
                    id: taskIcon

                    source: dockItem.model.decoration
                    width: Plasmoid.configuration.iconSize * dockItem.scaleFactor
                    height: width
                    y: (dockItem.height - height) / 2
                }

                Rectangle {
                    visible: dockItem.model.IsWindow
                    width: 6
                    height: 6
                    radius: 3
                    anchors.horizontalCenter: taskIcon.horizontalCenter
                    anchors.bottom: parent.bottom
                    color: dockItem.model.IsActive ? "#0A84FF" : "#b3ffffff"
                }

                Text {
                    visible: pointerArea.containsMouse
                    text: dockItem.model.display
                    color: "#f8fafc"
                    font.pixelSize: 12
                    anchors.horizontalCenter: taskIcon.horizontalCenter
                    anchors.bottom: taskIcon.top
                    anchors.bottomMargin: 6
                }

                MouseArea {
                    id: pointerArea

                    anchors.fill: parent
                    hoverEnabled: true
                    acceptedButtons: Qt.LeftButton | Qt.RightButton

                    onEntered: root.pointerX = dockItem.x + width / 2
                    onPositionChanged: function(mouse) {
                        root.pointerX = dockItem.x + mouse.x;
                    }
                    onExited: root.pointerX = -1
                    onClicked: function(mouse) {
                        if (mouse.button === Qt.RightButton) {
                            itemMenu.popup();
                        } else {
                            dockTasks.requestActivate(dockTasks.makeModelIndex(dockItem.index));
                        }
                    }
                }

                DragHandler {
                    id: dragHandler
                    target: dockItem
                }

                DropArea {
                    anchors.fill: parent

                    onDropped: function(drop) {
                        if (!drop.source || drop.source === dockItem) {
                            return;
                        }

                        const sourceIndex = drop.source.index;
                        if (sourceIndex < 0 || sourceIndex >= dockTasks.launcherCount
                                || dockItem.index >= dockTasks.launcherCount) {
                            return;
                        }

                        if (sourceIndex !== dockItem.index
                                && dockTasks.move(sourceIndex, dockItem.index)) {
                            dockTasks.syncLaunchers();
                        }
                        drop.acceptProposedAction();
                    }
                }

                Menu {
                    id: itemMenu

                    MenuItem {
                        text: qsTr("Keep in Dock")
                        visible: !dockItem.model.IsLauncher && !dockItem.model.HasLauncher
                        onTriggered: {
                            if (!dockTasks.requestAddLauncher(dockItem.model.LauncherUrl)) {
                                console.warn("Unable to pin launcher:", dockItem.model.LauncherUrl);
                            }
                        }
                    }

                    MenuItem {
                        text: qsTr("Remove from Dock")
                        visible: dockItem.model.IsLauncher || dockItem.model.HasLauncher
                        onTriggered: {
                            if (!dockTasks.requestRemoveLauncher(dockItem.model.LauncherUrl)) {
                                console.warn("Unable to remove dock launcher:", dockItem.model.LauncherUrl);
                            }
                        }
                    }

                    MenuSeparator {
                        visible: dockItem.model.IsWindow
                    }

                    MenuItem {
                        text: dockItem.model.IsMinimized ? qsTr("Show") : qsTr("Hide")
                        visible: dockItem.model.IsWindow && dockItem.model.IsMinimizable
                        onTriggered: dockTasks.requestToggleMinimized(
                                         dockTasks.makeModelIndex(dockItem.index))
                    }

                    MenuItem {
                        text: qsTr("Quit")
                        visible: dockItem.model.IsWindow && dockItem.model.IsClosable
                        onTriggered: dockTasks.requestClose(
                                         dockTasks.makeModelIndex(dockItem.index))
                    }
                }
            }
        }

        Rectangle {
            width: 1
            height: 40
            anchors.verticalCenter: parent.verticalCenter
            color: "#80ffffff"
        }

        Item {
            id: downloadsItem

            readonly property real scaleFactor: root.scaleFor(taskRepeater.count + 1)

            width: Plasmoid.configuration.iconSize * scaleFactor
            height: width
            y: (parent.height - height) / 2

            Behavior on width {
                NumberAnimation {
                    duration: 220
                    easing.type: Easing.OutCubic
                }
            }
            Behavior on height {
                NumberAnimation {
                    duration: 220
                    easing.type: Easing.OutCubic
                }
            }

            Kirigami.Icon {
                id: downloadsIcon

                source: "vibed-downloads"
                width: Plasmoid.configuration.iconSize * downloadsItem.scaleFactor
                height: width
                anchors.centerIn: parent
            }

            Text {
                visible: downloadsPointer.containsMouse
                text: StandardPaths.displayName(StandardPaths.DownloadLocation)
                color: "#f8fafc"
                font.pixelSize: 12
                anchors.horizontalCenter: downloadsIcon.horizontalCenter
                anchors.bottom: downloadsIcon.top
                anchors.bottomMargin: 6
            }

            MouseArea {
                id: downloadsPointer

                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton

                onEntered: root.pointerX = downloadsItem.x + width / 2
                onPositionChanged: function(mouse) {
                    root.pointerX = downloadsItem.x + mouse.x;
                }
                onExited: root.pointerX = -1
                onClicked: {
                    const location = StandardPaths.writableLocation(StandardPaths.DownloadLocation);
                    if (location.toString().length === 0 || !Qt.openUrlExternally(location)) {
                        console.warn("Unable to open the Downloads folder:", location);
                    }
                }
            }
        }

        Item {
            id: trashItem

            readonly property real scaleFactor: root.scaleFor(taskRepeater.count + 2)

            width: Plasmoid.configuration.iconSize * scaleFactor
            height: width
            y: (parent.height - height) / 2

            Behavior on width {
                NumberAnimation {
                    duration: 220
                    easing.type: Easing.OutCubic
                }
            }
            Behavior on height {
                NumberAnimation {
                    duration: 220
                    easing.type: Easing.OutCubic
                }
            }

            Kirigami.Icon {
                id: trashIcon

                source: "vibed-trash"
                width: Plasmoid.configuration.iconSize * trashItem.scaleFactor
                height: width
                anchors.centerIn: parent
            }

            Text {
                visible: trashPointer.containsMouse
                text: qsTr("Trash")
                color: "#f8fafc"
                font.pixelSize: 12
                anchors.horizontalCenter: trashIcon.horizontalCenter
                anchors.bottom: trashIcon.top
                anchors.bottomMargin: 6
            }

            MouseArea {
                id: trashPointer

                anchors.fill: parent
                hoverEnabled: true
                acceptedButtons: Qt.LeftButton

                onEntered: root.pointerX = trashItem.x + width / 2
                onPositionChanged: function(mouse) {
                    root.pointerX = trashItem.x + mouse.x;
                }
                onExited: root.pointerX = -1
                onClicked: {
                    if (!Qt.openUrlExternally("trash:/")) {
                        console.warn("Unable to open the Trash location.");
                    }
                }
            }

            DropArea {
                id: trashDropArea

                anchors.fill: parent

                onDropped: function(drop) {
                    const source = drop.source;
                    if (!source || !source.model
                            || (!source.model.IsLauncher && !source.model.HasLauncher)) {
                        return;
                    }

                    if (!dockTasks.requestRemoveLauncher(source.model.LauncherUrl)) {
                        console.warn("Unable to remove dock launcher:", source.model.LauncherUrl);
                        return;
                    }
                    drop.acceptProposedAction();
                }
            }
        }
    }
}
