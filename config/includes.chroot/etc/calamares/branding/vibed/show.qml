import QtQuick 2.0
import calamares.slideshow 1.0

Presentation {
    id: presentation
    width: 1000
    height: 440

    Timer {
        interval: 8000
        running: true
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#0b1120" }
                GradientStop { position: 1.0; color: "#1e3a5f" }
            }
            Column {
                anchors.centerIn: parent
                spacing: 16
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Welcome to Vibed OS"
                    color: "#f8fafc"
                    font.pixelSize: 38
                    font.bold: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Built on vibes. Runs on Debian 13."
                    color: "#7dd3fc"
                    font.pixelSize: 20
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#0f172a" }
                GradientStop { position: 1.0; color: "#312e81" }
            }
            Column {
                anchors.centerIn: parent
                spacing: 14
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Liquid Glass Desktop"
                    color: "#f8fafc"
                    font.pixelSize: 34
                    font.bold: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Real-time GPU refraction, frosted blur, and adaptive fallbacks."
                    color: "#c7d2fe"
                    font.pixelSize: 18
                }
            }
        }
    }

    Slide {
        Rectangle {
            anchors.fill: parent
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#052e2b" }
                GradientStop { position: 1.0; color: "#134e4a" }
            }
            Column {
                anchors.centerIn: parent
                spacing: 14
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Private, Open & Zero-Cost Calls"
                    color: "#f0fdfa"
                    font.pixelSize: 34
                    font.bold: true
                }
                Text {
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: "Local P2P VibeTime codes, Thunderbird, NeoChat, KeePassXC & Btrfs snapshots."
                    color: "#99f6e4"
                    font.pixelSize: 17
                }
            }
        }
    }
}
