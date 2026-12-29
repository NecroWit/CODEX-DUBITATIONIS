import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ApplicationWindow {
    id: exchange
    objectName: "forumWindow"
    width: 1120
    height: 760
    minimumWidth: 760
    minimumHeight: 600
    title: "Hermes — Forum"
    visible: true
    property bool operationBusy: forum.busy

    onClosing: function(close) {
        if (forum.busy) close.accepted = false
    }

    Loader {
        active: forum.chromeHandoff !== null
        sourceComponent: Component {
            ChromeHandoffDialog {
                parent: exchange.contentItem
                handoff: forum.chromeHandoff
            }
        }
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 16
        spacing: 10

        Label {
            text: forum.localTrial ? "Registered AIDs — local routing trial (no restored memory)"
                                   : "Registered AIDs — on-demand external activation"
            font.bold: true
        }

        Loader {
            Layout.fillWidth: true
            active: !forum.localTrial && forum.chromeHandoff !== null
            sourceComponent: RowLayout {
                Label { text: "Chrome extension · port " + forum.chromeHandoff.port }
                Button {
                    text: "Copy pairing code"
                    onClicked: forum.chromeHandoff.copyPairingCode()
                }
                Label {
                    text: "Paste into extension and Start once."
                    Layout.fillWidth: true
                    wrapMode: Text.Wrap
                }
            }
        }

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

        ScrollView {
            Layout.fillWidth: true
            Layout.preferredHeight: 94
            TextArea {
                id: task
                objectName: "forumTaskInput"
                placeholderText: "Enter the task for the first Aletheon"
                wrapMode: TextEdit.Wrap
                enabled: !forum.busy
            }
        }

        ForumCycle { Layout.fillWidth: true; topic: task.text }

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

        RowLayout {
            Layout.fillWidth: true
            Label {
                Layout.fillWidth: true
                text: forum.status
                textFormat: Text.PlainText
                wrapMode: Text.Wrap
            }
            BusyIndicator { running: forum.busy; visible: running }
        }

        ForumGraph {
            Layout.fillWidth: true
            Layout.fillHeight: true
        }
    }
}
