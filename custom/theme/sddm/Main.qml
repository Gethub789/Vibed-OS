import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import SddmComponents 2.0

Rectangle {
    id: root
    width: 1920
    height: 1080
    color: "#050816"

    property date now: new Date()
    Timer {
        interval: 1000
        running: true
        repeat: true
        onTriggered: root.now = new Date()
    }

    Image {
        anchors.fill: parent
        source: "/usr/share/wallpapers/VibedGlass/contents/images/dark.svg"
        fillMode: Image.PreserveAspectCrop
    }

    // Large calm lockscreen clock above login card
    Column {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.top: parent.top
        anchors.topMargin: parent.height * 0.14
        spacing: 6
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatDate(root.now, "dddd, d MMMM")
            font.pixelSize: 22
            font.weight: Font.Medium
            color: "#e2e8f0"
            opacity: 0.88
        }
        Text {
            anchors.horizontalCenter: parent.horizontalCenter
            text: Qt.formatTime(root.now, "hh:mm")
            font.pixelSize: 96
            font.weight: Font.Bold
            color: "#f8fafc"
        }
    }

    // Frosted glass login card
    Rectangle {
        anchors.horizontalCenter: parent.horizontalCenter
        anchors.bottom: parent.bottom
        anchors.bottomMargin: parent.height * 0.14
        width: 340
        height: 290
        radius: 26
        color: "#660f172a"
        border.color: "#55ffffff"
        border.width: 1

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 28
            spacing: 12

            Rectangle {
                Layout.alignment: Qt.AlignHCenter
                width: 68; height: 68; radius: 34
                gradient: Gradient {
                    GradientStop { position: 0.0; color: "#38bdf8" }
                    GradientStop { position: 1.0; color: "#6366f1" }
                }
                border.color: "#88ffffff"
                border.width: 2
                Image {
                    anchors.centerIn: parent
                    source: "/usr/share/pixmaps/vibed-logo.svg"
                    sourceSize.width: 40
                    sourceSize.height: 40
                }
            }

            TextField {
                id: userField
                Layout.fillWidth: true
                placeholderText: "Username"
                text: userModel.lastUser
                color: "#f8fafc"
                horizontalAlignment: TextInput.AlignHCenter
                background: Rectangle {
                    radius: 16; color: "#441e293b"; border.color: "#44ffffff"
                }
            }

            TextField {
                id: passField
                Layout.fillWidth: true
                echoMode: TextInput.Password
                placeholderText: "Enter Password"
                focus: true
                color: "#f8fafc"
                horizontalAlignment: TextInput.AlignHCenter
                background: Rectangle {
                    radius: 16; color: "#441e293b"; border.color: "#44ffffff"
                }
                onAccepted: sddm.login(userField.text, passField.text, sessionModel.lastIndex)
            }

            Button {
                Layout.fillWidth: true
                text: "Unlock"
                onClicked: sddm.login(userField.text, passField.text, sessionModel.lastIndex)
                background: Rectangle {
                    radius: 16
                    gradient: Gradient {
                        orientation: Gradient.Horizontal
                        GradientStop { position: 0.0; color: "#38bdf8" }
                        GradientStop { position: 1.0; color: "#6366f1" }
                    }
                }
                contentItem: Text {
                    text: parent.text; color: "#ffffff"; font.bold: true
                    horizontalAlignment: Text.AlignHCenter; verticalAlignment: Text.AlignVCenter
                }
            }

            Label {
                id: errorLabel
                Layout.alignment: Qt.AlignHCenter
                color: "#f87171"; font.pixelSize: 12; text: ""
            }
        }
    }

    // Power controls (bottom-right)
    Row {
        anchors.right: parent.right
        anchors.bottom: parent.bottom
        anchors.margins: 28
        spacing: 12

        Button {
            text: "Sleep"
            visible: sddm.canSuspend
            onClicked: sddm.suspend()
            background: Rectangle { radius: 12; color: "#441e293b"; border.color: "#44ffffff" }
            contentItem: Text { text: parent.text; color: "#e2e8f0"; leftPadding: 14; rightPadding: 14; topPadding: 6; bottomPadding: 6 }
        }
        Button {
            text: "Restart"
            visible: sddm.canReboot
            onClicked: sddm.reboot()
            background: Rectangle { radius: 12; color: "#441e293b"; border.color: "#44ffffff" }
            contentItem: Text { text: parent.text; color: "#e2e8f0"; leftPadding: 14; rightPadding: 14; topPadding: 6; bottomPadding: 6 }
        }
        Button {
            text: "Shut Down"
            visible: sddm.canPowerOff
            onClicked: sddm.powerOff()
            background: Rectangle { radius: 12; color: "#441e293b"; border.color: "#44ffffff" }
            contentItem: Text { text: parent.text; color: "#f87171"; leftPadding: 14; rightPadding: 14; topPadding: 6; bottomPadding: 6 }
        }
    }

    Connections {
        target: sddm
        function onLoginFailed() {
            errorLabel.text = "Incorrect username or password"
            passField.text = ""
            passField.focus = true
        }
    }
}
