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
        anchors.margins: 12
        spacing: 10
        TabBar {
            id: tabs
            objectName: "forumTabs"
            Layout.fillWidth: true
            TabButton { text: "Live" }
            TabButton { text: "View" }
            onCurrentIndexChanged: if (currentIndex === 1) forum.archive.ensureLoaded()
        }
        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: tabs.currentIndex
            Item { ForumLive { anchors.fill: parent } }
            Item { ForumView { anchors.fill: parent; archive: forum.archive } }
        }
    }
}
