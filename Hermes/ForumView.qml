import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: browser
    required property var archive
    readonly property var records: archive.records
    spacing: 8
    RowLayout {
        Layout.fillWidth: true
        Button {
            id: catalogue
            text: "Catalogue"
            checkable: true
            checked: true
        }
        Label {
            Layout.fillWidth: true
            textFormat: Text.PlainText
            elide: Text.ElideRight
            text: archive.loading ? "Loading…" : archive.selected >= 0 && records[archive.selected]
                ? records[archive.selected].title : forum.forumBranch + "  ·  " + records.length + " records"
        }
        Button {
            visible: archive.needsUpdate
            enabled: !archive.loading
            text: "Update index…"
            onClicked: confirmIndex.open()
        }
        Dialog {
            id: confirmIndex
            parent: Overlay.overlay
            anchors.centerIn: parent
            modal: true
            title: "Commit Forum.index.yaml to " + forum.forumBranch + "?"
            standardButtons: Dialog.Ok | Dialog.Cancel
            onAccepted: browser.archive.publishIndex()
        }
        Button {
            objectName: "refreshArchive"
            text: "Refresh"
            enabled: !archive.loading
            onClicked: archive.refresh()
        }
    }
    Label {
        Layout.fillWidth: true
        text: archive.error
        visible: text.length > 0
        textFormat: Text.PlainText
        wrapMode: Text.Wrap
        color: "#b54722"
    }
    RowLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 10
        ColumnLayout {
            visible: catalogue.checked
            Layout.preferredWidth: Math.min(300, browser.width * 0.29)
            Layout.maximumWidth: Layout.preferredWidth
            Layout.fillHeight: true
            TextField {
                id: search
                objectName: "archiveSearch"
                Layout.fillWidth: true
                placeholderText: "Title, author, type or ID"
                selectByMouse: true
            }
            ListView {
                id: list
                objectName: "archiveList"
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                spacing: 4
                enabled: !archive.loading
                model: {
                    const term = search.text.trim().toLowerCase()
                    return term ? browser.records.filter(r =>
                        [r.title, r.author, r.kind, r.address].join(" ").toLowerCase().includes(term))
                        : browser.records
                }
                ScrollBar.vertical: ScrollBar {}
                Label {
                    anchors.centerIn: parent
                    visible: !list.count && !archive.loading && !archive.error
                    text: search.text.length ? "No matches" : "Forum is empty"
                }
                delegate: ItemDelegate {
                    required property var modelData
                    readonly property bool chosen: modelData.row === browser.archive.selected
                    width: ListView.view.width - 12
                    padding: 10
                    hoverEnabled: true
                    ToolTip.visible: hovered
                    ToolTip.text: modelData.address
                    onClicked: {
                        browser.archive.select(modelData.row)
                        if (browser.width < 920) catalogue.checked = false
                    }
                    background: Rectangle {
                        radius: 6
                        color: parent.chosen ? "#dceaff" : parent.hovered ? "#eaf1fb" : "#f5f7fa"
                        border.color: parent.chosen ? "#487bb5" : "#d7e0ec"
                    }
                    contentItem: Column {
                        spacing: 4
                        Label {
                            width: parent.width
                            textFormat: Text.PlainText
                            text: modelData.kind + "  ·  " + modelData.author
                            color: "#20599b"
                            elide: Text.ElideRight
                        }
                        Label {
                            width: parent.width
                            textFormat: Text.PlainText
                            text: modelData.title
                            color: "#152944"
                            font.bold: true
                            wrapMode: Text.Wrap
                            maximumLineCount: 3
                            elide: Text.ElideRight
                        }
                        Label {
                            width: parent.width
                            textFormat: Text.PlainText
                            text: modelData.count + " incoming  ·  " + modelData.address
                            color: "#50657d"
                            elide: Text.ElideMiddle
                        }
                    }
                }
            }
        }
        ForumGraph {
            objectName: "archiveGraph"
            Layout.fillWidth: true
            Layout.fillHeight: true
            messages: browser.archive.messages
            emptyText: browser.archive.loading ? "Loading…" : "Choose a record from the catalogue."
        }
    }
}
