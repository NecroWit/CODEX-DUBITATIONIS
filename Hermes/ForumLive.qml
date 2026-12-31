import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: live
    readonly property bool hasCycle: forum.cycleParticipants.length > 0
    readonly property bool direct: !hasCycle || directButton.checked
    spacing: 8

    ScrollView {
        Layout.fillWidth: true
        Layout.preferredHeight: 66
        TextArea {
            id: task
            objectName: "forumTaskInput"
            placeholderText: live.direct ? "Enter a task" : "Start a discussion…"
            wrapMode: TextEdit.Wrap
            enabled: !forum.busy
        }
    }

    ForumCycle {
        Layout.fillWidth: true
        topic: task.text
        visible: !live.direct
    }
    ColumnLayout {
        Layout.fillWidth: true
        visible: live.direct
        RowLayout {
            Layout.fillWidth: true
            Label { text: "Task AID" }
            ComboBox {
                id: taskAid
                objectName: "taskAidSelector"
                Layout.fillWidth: true
                model: forum.participants
                textRole: "label"
                valueRole: "aid"
                enabled: !forum.busy
            }
            Button {
                objectName: "sendTaskButton"
                text: "Send task"
                enabled: (!forum.localTrial || hermes.connected) && !hermes.busy && !forum.busy
                         && taskAid.currentIndex >= 0 && forum.canActivate(taskAid.currentValue)
                         && task.text.trim().length > 0
                onClicked: forum.submitTask(taskAid.currentValue, task.text)
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Label { text: "Analysis AID" }
            ComboBox {
                id: analysisAid
                objectName: "analysisAidSelector"
                Layout.fillWidth: true
                model: forum.participants
                textRole: "label"
                valueRole: "aid"
                Component.onCompleted: if (count > 1) currentIndex = 1
                enabled: !forum.busy
            }
            Button {
                objectName: "sendAnalysisButton"
                text: "Send AKF for analysis"
                enabled: (!forum.localTrial || hermes.connected) && !hermes.busy && !forum.busy
                         && analysisAid.currentIndex >= 0 && forum.canActivate(analysisAid.currentValue)
                         && !forum.cycleOutput && forum.firstAkf.length > 0
                         && analysisAid.currentValue !== forum.firstAid
                onClicked: forum.sendForAnalysis(analysisAid.currentValue)
            }
        }

    }
    RowLayout {
        Layout.fillWidth: true
        BusyIndicator { running: forum.busy; visible: running; implicitHeight: 24; implicitWidth: 24 }
        Label {
            Layout.fillWidth: true
            text: forum.status
            textFormat: Text.PlainText
            elide: Text.ElideRight
            ToolTip.visible: statusHover.hovered
            ToolTip.text: text
            HoverHandler { id: statusHover }
        }
        Button {
            visible: forum.chromeHandoff !== null
            text: "Copy pairing code"
            onClicked: forum.chromeHandoff.copyPairingCode()
            ToolTip.visible: hovered
            ToolTip.text: forum.chromeHandoff ? "Chrome · port " + forum.chromeHandoff.port : ""
        }
        Button {
            id: directButton
            objectName: "directButton"
            visible: live.hasCycle
            enabled: !forum.busy
            text: "Direct AID"
            checkable: true
        }
        Button {
            id: logToggle
            text: "Session log"
            checkable: true
        }
    }
    ForumGraph {
        objectName: "forumGraph"
        Layout.fillWidth: true
        Layout.fillHeight: true
        visible: !logToggle.checked
        messages: forum.messages
    }
    ColumnLayout {
        visible: logToggle.checked
        Layout.fillHeight: true
        Layout.fillWidth: true
        Label {
            Layout.fillWidth: true
            text: forum.logPath
            elide: Text.ElideMiddle
        }
        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            TextArea {
                readOnly: true
                selectByMouse: true
                textFormat: TextEdit.PlainText
                wrapMode: TextEdit.Wrap
                text: logToggle.checked ? forum.logText : ""
                onTextChanged: cursorPosition = length
            }
        }
    }
}
