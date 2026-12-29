import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: graph
    objectName: "forumGraph"
    property var rows: forum.messages.rows
    property int selected: 0
    property int version: forum.messages.version
    property int mode: 0
    readonly property var modes: ["Summary", "Content", "Summary + Content", "AKF"]
    spacing: 6

    function jump(node) {
        if (node < 0 || node >= rows.length) return
        selected = node
        const item = cards.itemAt(node)
        if (item) reader.contentY = Math.max(0, Math.min(item.y, reader.contentHeight - reader.height))
        map.reveal(node)
    }
    function refresh() {
        column.forceLayout()
        jump(Math.min(selected, rows.length - 1))
    }
    onModeChanged: Qt.callLater(refresh)
    onVersionChanged: selected = 0
    onRowsChanged: Qt.callLater(refresh)

    RowLayout {
        Layout.fillWidth: true
        spacing: 3
        Repeater {
            model: graph.modes
            Button {
                required property int index
                required property string modelData
                text: modelData
                checked: graph.mode === index && !logToggle.checked
                onClicked: {
                    logToggle.checked = false
                    graph.mode = index
                }
            }
        }
        Item { Layout.fillWidth: true }
        Button {
            text: "History"
            visible: forum.messages.canLoad
            enabled: !forum.busy && !forum.messages.loading
            onClicked: {
                history.open()
                forum.messages.load()
            }
        }
        Button {
            id: logToggle
            text: "Session log"
            checkable: true
            onCheckedChanged: if (!checked) Qt.callLater(graph.refresh)
        }
    }

    Rectangle {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.minimumHeight: 125
        visible: !logToggle.checked
        color: "#f3f6fa"
        radius: 8
        border.color: "#d7e0ec"
        Label {
            anchors.centerIn: parent
            visible: graph.rows.length === 0
            text: forum.messages.canLoad ? "Open History or start a discussion." : "Messages will appear here."
            color: "#50657d"
        }
        RowLayout {
            anchors.fill: parent
            anchors.margins: 6
            spacing: 2
            visible: graph.rows.length > 0
            DiscussionMap {
                id: map
                Layout.preferredWidth: Math.min(260, graph.width * 0.3)
                Layout.fillHeight: true
                rows: graph.rows
                selected: graph.selected
                onNavigate: node => graph.jump(node)
            }
            Flickable {
                id: reader
                Layout.fillHeight: true
                Layout.fillWidth: true
                clip: true
                boundsBehavior: Flickable.StopAtBounds
                contentWidth: width
                contentHeight: column.height
                ScrollBar.vertical: ScrollBar {}
                onContentYChanged: {
                    if (!moving) return
                    for (let i = cards.count - 1; i >= 0; --i) {
                        const item = cards.itemAt(i)
                        if (item && item.y <= contentY + 14) {
                            graph.selected = i
                            break
                        }
                    }
                }
                Column {
                    id: column
                    width: reader.width - 14
                    spacing: 8
                    Repeater {
                        id: cards
                        model: graph.rows
                        delegate: MessageCard {
                            required property int index
                            required property var modelData
                            width: column.width
                            record: modelData
                            number: index + 1
                            mode: graph.mode
                            selected: index === graph.selected
                            onNavigate: node => graph.jump(node)
                        }
                    }
                }
            }
        }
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
    Dialog {
        id: history
        parent: Overlay.overlay
        anchors.centerIn: parent
        width: Math.min(680, parent.width - 48)
        height: Math.min(480, parent.height - 48)
        modal: true
        title: "Discussions · " + forum.forumBranch
        standardButtons: Dialog.Close
        contentItem: ListView {
            clip: true
            model: forum.messages.topics
            ScrollBar.vertical: ScrollBar {}
            Label {
                anchors.centerIn: parent
                width: parent.width - 24
                wrapMode: Text.Wrap
                textFormat: Text.PlainText
                horizontalAlignment: Text.AlignHCenter
                visible: forum.messages.loading || !forum.messages.topics.length
                text: forum.messages.loading ? "Loading…" : forum.messages.error || "No saved discussions."
            }
            delegate: ItemDelegate {
                required property int index
                required property var modelData
                width: ListView.view.width - 12
                enabled: !forum.messages.loading
                contentItem: Column {
                    Label {
                        width: parent.width
                        text: modelData.title
                        textFormat: Text.PlainText
                        elide: Text.ElideRight
                        font.bold: true
                    }
                    Label {
                        width: parent.width
                        text: modelData.count + " replies  ·  " + modelData.address
                        textFormat: Text.PlainText
                        opacity: 0.7
                        elide: Text.ElideRight
                    }
                }
                onClicked: {
                    forum.messages.select(index)
                    logToggle.checked = false
                    history.close()
                }
            }
        }
    }
}
