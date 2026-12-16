import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: window
    visible: true
    width: 1000
    height: 680
    minimumWidth: 620
    minimumHeight: 430
    title: "Hermes"

    Component.onCompleted: hermes.connectOllama()

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 18
        spacing: 12

        RowLayout {
            Layout.fillWidth: true

            Label {
                text: "Hermes"
                font.pixelSize: 24
                font.bold: true
            }

            Item { Layout.fillWidth: true }

            Button {
                text: "Reconnect"
                enabled: !hermes.busy
                onClicked: hermes.connectOllama()
            }

            Button {
                text: "Clear chat"
                enabled: !hermes.busy
                onClicked: hermes.clearChat()
            }
        }

        Label { text: hermes.endpoint + "  |  " + hermes.modelName; font.pixelSize: 13 }
        Label {
            Layout.fillWidth: true
            text: hermes.status
            textFormat: Text.PlainText
            wrapMode: Text.Wrap
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true

            TextArea {
                id: output
                readOnly: true
                selectByMouse: true
                textFormat: TextEdit.PlainText
                wrapMode: TextEdit.Wrap
                text: hermes.transcript
                onTextChanged: cursorPosition = length
            }
        }

        TextArea {
            id: prompt
            Layout.fillWidth: true
            Layout.preferredHeight: 90
            placeholderText: "Message or task for the handoff"
            wrapMode: TextEdit.Wrap
            enabled: !hermes.busy
        }

        RowLayout {
            Layout.fillWidth: true
            Item { Layout.fillWidth: true }
            BusyIndicator { running: hermes.busy; visible: running }
            Button {
                text: "Handoff"
                enabled: hermes.connected && !hermes.busy && prompt.text.trim().length > 0
                onClicked: hermes.startHandoff(prompt.text)
            }
            Button {
                text: "Send"
                enabled: hermes.connected && !hermes.busy && prompt.text.trim().length > 0
                onClicked: {
                    // Keep the prompt available for retry if the request fails.
                    hermes.send(prompt.text)
                }
            }
        }
    }

    Connections {
        target: hermes
        function onResponseReceived() { prompt.clear() }
    }
}
