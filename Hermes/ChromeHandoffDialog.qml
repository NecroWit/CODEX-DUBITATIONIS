import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Dialog {
    id: dialog
    required property var handoff
    title: "Chrome — Aletheon activation"
    modal: true
    closePolicy: Popup.NoAutoClose
    width: Math.min(760, parent.width - 40)
    height: Math.min(680, parent.height - 40)
    anchors.centerIn: parent
    visible: handoff.pending
    onOpened: response.clear()

    ColumnLayout {
        anchors.fill: parent
        spacing: 8

        Label { text: "AID: " + handoff.aid; font.bold: true }
        Label {
            text: handoff.url
            Layout.fillWidth: true
            elide: Text.ElideMiddle
            textFormat: Text.PlainText
        }
        Label {
            text: handoff.payloadClaimed
                  ? "The extension claimed the payload. Check the target chat, then paste its AKF response below."
                  : "Waiting for the Chrome extension. Keep the exact target chat open and the extension started."
            Layout.fillWidth: true
            wrapMode: Text.Wrap
        }
        ScrollView {
            Layout.fillWidth: true
            Layout.preferredHeight: 100
            TextArea {
                text: handoff.outgoing
                textFormat: TextEdit.PlainText
                readOnly: true
                selectByMouse: true
                wrapMode: TextEdit.Wrap
            }
        }
        Label { text: "Response AKF"; font.bold: true }
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            TextArea {
                id: response
                objectName: "chromeResponse"
                placeholderText: "Paste the response from the activated chat"
                textFormat: TextEdit.PlainText
                wrapMode: TextEdit.Wrap
            }
        }
        RowLayout {
            Layout.fillWidth: true
            Item { Layout.fillWidth: true }
            Button { text: "Cancel"; onClicked: handoff.cancel() }
            Button {
                text: "Return AKF"
                objectName: "chromeReturnAkf"
                enabled: handoff.payloadClaimed && response.text.trim().length > 0
                onClicked: handoff.submit(response.text)
            }
        }
    }
}
