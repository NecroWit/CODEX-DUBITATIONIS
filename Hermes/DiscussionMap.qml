import QtQuick
import QtQuick.Controls

Rectangle {
    id: map
    required property var rows
    required property int selected
    signal navigate(int node)
    readonly property int step: 43
    color: "#f3f6fa"
    clip: true

    function reveal(i) {
        const top = i * step
        if (top < view.contentY || top + step > view.contentY + view.height)
            view.contentY = Math.max(0, Math.min(top - step, view.contentHeight - view.height))
    }

    onSelectedChanged: {
        edges.requestPaint()
        Qt.callLater(reveal, selected)
    }
    onRowsChanged: edges.requestPaint()

    Flickable {
        id: view
        anchors.fill: parent
        contentWidth: width
        contentHeight: map.rows.length * map.step
        boundsBehavior: Flickable.StopAtBounds
        ScrollBar.vertical: ScrollBar {}
        onContentYChanged: edges.requestPaint()
        Canvas {
            id: edges
            width: view.width
            height: view.height
            y: view.contentY
            onPaint: {
                const ctx = getContext("2d")
                ctx.clearRect(0, 0, width, height)
                const x = 65
                for (let pass = 0; pass < 2; ++pass) {
                    for (let i = 0; i < map.rows.length; ++i) {
                        for (const link of map.rows[i].links) {
                            const j = link.node
                            if (j < 0) continue
                            const active = i === map.selected || j === map.selected
                            if (active !== (pass === 1)) continue
                            const a = (i + 0.5) * map.step - view.contentY
                            const b = (j + 0.5) * map.step - view.contentY
                            const span = Math.abs(i - j)
                            const bend = x - Math.min(76, 16 + span * 6)
                            const end = b + (a >= b ? 5 : -5)
                            ctx.lineWidth = active ? 2 : 1.2
                            ctx.strokeStyle = active ? "#2061ad" : "#adbed1"
                            ctx.beginPath()
                            ctx.moveTo(x, a - (a >= b ? 5 : -5))
                            ctx.bezierCurveTo(bend, a - (span ? 0 : 18), bend, b + (span ? 0 : 18), x, end)
                            ctx.stroke()
                            ctx.beginPath()
                            ctx.moveTo(x - 5, end - 3)
                            ctx.lineTo(x, end)
                            ctx.lineTo(x - 5, end + 3)
                            ctx.stroke()
                        }
                    }
                }
            }
        }
        Repeater {
            model: map.rows
            delegate: ItemDelegate {
                required property int index
                required property var modelData
                x: 65
                y: index * map.step + 4
                height: map.step - 8
                width: view.width - x - 12
                hoverEnabled: true
                onClicked: map.navigate(index)
                ToolTip.visible: hovered
                ToolTip.text: modelData.title || modelData.recordId
                background: Rectangle {
                    radius: 7
                    color: index === map.selected ? "#20599b" : parent.hovered ? "#e0ecfb" : "#ffffff"
                    border.color: index === map.selected ? "#20599b" : "#d7e0ec"
                }
                contentItem: Text {
                    text: (index + 1) + "   " + modelData.author
                    textFormat: Text.PlainText
                    color: index === map.selected ? "#ffffff" : "#233b58"
                    font.pixelSize: 13
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                    verticalAlignment: Text.AlignVCenter
                }
            }
        }
    }
}
