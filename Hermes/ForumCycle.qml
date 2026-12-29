import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

RowLayout {
    id: controls
    required property string topic
    property var selected: []
    visible: participants.count > 0
    Button {
        objectName: "chooseParticipants"
        text: "Participants (" + controls.selected.length + ")"
        enabled: !forum.busy
        onClicked: menu.open()
        Dialog {
            id: menu
            objectName: "participantDialog"
            title: "Select chats in speaking order"
            parent: Overlay.overlay
            anchors.centerIn: parent
            width: Math.min(610, parent.width - 48)
            modal: true
            standardButtons: Dialog.Close
            Column {
                Repeater {
                    id: participants
                    model: forum.cycleParticipants
                    CheckBox {
                        required property var modelData
                        objectName: "select-" + modelData.aid
                        text: (checked ? (controls.selected.indexOf(modelData.aid) + 1) + ". " : "") + modelData.label
                        checkable: true
                        onClicked: {
                            const aid = modelData.aid
                            controls.selected = checked ? controls.selected.concat([aid])
                                                        : controls.selected.filter(x => x !== aid)
                        }
                    }
                }
            }
        }
    }
    Label { text: "Rounds" }
    SpinBox { id: rounds; from: 1; to: 100; editable: true; enabled: !forum.busy }
    Label { text: "KD (s)" }
    SpinBox { id: kd; from: 1; to: 86400; value: 60; editable: true; enabled: !forum.busy }
    Item { Layout.fillWidth: true }
    Button {
        objectName: "publishForum"
        text: "Publish & start"
        enabled: !forum.busy && !hermes.busy && controls.selected.length > 0 && controls.topic.trim().length > 0
        onClicked: confirm.open()
    }
    Button { objectName: "stopForum"; text: "Stop"; enabled: forum.cycling; onClicked: forum.stopCycle() }
    Dialog {
        id: confirm
        objectName: "confirmForum"
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: Math.min(600, parent.width - 48)
        modal: true
        title: "Publish task to origin/" + forum.forumBranch + " · Forum/"
        standardButtons: Dialog.Ok | Dialog.Cancel
        Label {
            width: parent.width
            wrapMode: Text.Wrap
            textFormat: Text.PlainText
            text: "The topic will be committed to Git. Each chat will be asked to publish its answer.\n\n"
                  + rounds.value + " round(s) in this order:\n" + controls.selected.join("\n")
        }
        onAccepted: forum.startCycle(controls.selected, controls.topic, rounds.value, kd.value)
    }
}
