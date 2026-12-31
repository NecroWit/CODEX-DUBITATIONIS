import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: graph
    required property var messages
    property string emptyText: "Messages will appear here."
    property var rows: messages.rows
    property int selected: 0
    property int version: messages.version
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
                checked: graph.mode === index
                onClicked: {
                    graph.mode = index
                }
            }
        }
        Item { Layout.fillWidth: true }
    }

    Rectangle {
        Layout.fillWidth: true
        Layout.fillHeight: true
        Layout.minimumHeight: 125
        color: "#f3f6fa"
        radius: 8
        border.color: "#d7e0ec"
        Label {
            anchors.centerIn: parent
            visible: graph.rows.length === 0
            text: graph.emptyText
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
}
