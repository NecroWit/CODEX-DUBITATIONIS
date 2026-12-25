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

    property bool forumBusy: forumLoader.item ? forumLoader.item.operationBusy : false

    Loader {
        id: forumLoader
        active: false
        source: "ForumWindow.qml"
    }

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
                objectName: "openForumButton"
                text: "Forum"
                enabled: hermes.connected && !hermes.busy
                onClicked: {
                    forumLoader.active = true
                    if (forumLoader.item) {
                        forumLoader.item.show()
                        forumLoader.item.raise()
                    }
                }
            }

            Button {
                text: "Reconnect"
                enabled: !hermes.busy && !window.forumBusy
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
            placeholderText: "Message to the local model"
            wrapMode: TextEdit.Wrap
            enabled: !hermes.busy
        }

        RowLayout {
            Layout.fillWidth: true
            Item { Layout.fillWidth: true }
            BusyIndicator { running: hermes.busy; visible: running }
            Button {
                text: "Send"
                enabled: hermes.connected && !hermes.busy && !window.forumBusy && prompt.text.trim().length > 0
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
