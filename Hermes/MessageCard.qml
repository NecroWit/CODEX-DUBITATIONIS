import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Rectangle {
    id: card
    required property var record
    required property int number
    required property int mode
    required property bool selected
    signal navigate(int node)
    radius: 8
    color: "#ffffff"
    border.color: selected ? "#5b8ac2" : "#d7e0ec"
    height: body.implicitHeight + 26

    ColumnLayout {
        id: body
        x: 16
        y: 13
        width: parent.width - 32
        spacing: 8
        RowLayout {
            Layout.fillWidth: true
            Label {
                text: card.number + "   " + card.record.author
                textFormat: Text.PlainText
                font.bold: true
                color: "#20599b"
                Layout.maximumWidth: body.width * 0.48
                elide: Text.ElideRight
            }
            Label {
                text: card.record.revision ? "r" + card.record.revision : ""
                color: "#657891"
            }
            Item { Layout.fillWidth: true }
            Flow {
                Layout.preferredWidth: Math.min(body.width * 0.40, card.record.links.length * 58)
                Layout.maximumWidth: body.width * 0.40
                Layout.alignment: Qt.AlignRight
                layoutDirection: Qt.RightToLeft
                Repeater {
                    model: card.record.links
                    ToolButton {
                        required property var modelData
                        text: modelData.node >= 0 ? "→ " + (modelData.node + 1) : "↗"
                        enabled: modelData.node >= 0
                        hoverEnabled: true
                        ToolTip.visible: hovered
                        ToolTip.text: modelData.kind + " · " + modelData.address
                        onClicked: card.navigate(modelData.node)
                        contentItem: Text {
                            text: parent.text
                            color: "#20599b"
                            font.pixelSize: 13
                        }
                    }
                }
            }
        }
        Label {
            Layout.fillWidth: true
            text: card.mode === 0 && card.record.topic ? card.record.topic : card.record.title
            visible: text.length > 0 && card.mode !== 3
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
            font.pixelSize: 16
            font.bold: true
            color: "#152944"
        }
        TextEdit {
            objectName: "messageBody" + card.number
            Layout.fillWidth: true
            text: {
                const r = card.record
                if (card.mode === 3) return r.raw
                if (card.mode === 0) return r.summary || "—"
                if (card.mode === 1) return r.content || "—"
                return [r.summary, r.content].filter(t => t.length).join("\n\n") || "—"
            }
            textFormat: TextEdit.PlainText
            readOnly: true
            selectByMouse: true
            wrapMode: TextEdit.Wrap
            font.family: card.mode === 3 ? "Consolas, monospace" : Qt.application.font.family
            font.pixelSize: card.mode === 3 ? 13 : 15
            color: "#233b54"
            selectedTextColor: "white"
            selectionColor: "#20599b"
        }
    }
}
