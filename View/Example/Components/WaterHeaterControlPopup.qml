import QtQuick 2.15
import QtQuick.Controls 2.15
import QtQuick.Layouts 1.15
import "Ui.js" as Ui

SettingsPopup {
    id: root
    objectName: "boilerPopup"
    operationKind: "boiler"
    property string selectedMode: ""
    property bool temperatureEdited: false
    heading: "Ciepła woda"
    subtitle: "Temperatura i tryb bojlera"
    canApply: loaded && isFinite(temperature.value) && selectedMode !== "" && (!temperatureEdited || (temperature.value >= 40 && temperature.value <= 65))
    onOpened: { temperatureEdited = false; reset(); backend.load_device_settings("boiler", "boiler") }
    onApplyRequested: backend.apply_water_heater_settings(temperature.value, selectedMode, temperatureEdited)
    TemperatureStepper {
        id: temperature
        objectName: "boilerTemperature"
        minimum: 40; maximum: 65; Layout.fillWidth: true
        onEdited: {
            value = Math.max(minimum, Math.min(maximum, value))
            root.temperatureEdited = true
        }
    }
    Label {
        text: "Zmiana trybu zachowa temperaturę z bojlera. Przyciski +/− pozwalają ustawić 40–65°C."
        visible: root.loaded && !root.temperatureEdited && (temperature.value < 40 || temperature.value > 65)
        color: "#a9b8c6"; wrapMode: Text.WordWrap; Layout.fillWidth: true
    }
    Label { id: current; color: "#a9b8c6"; font.pixelSize: 16 }
    Label { text: "Tryb pracy"; color: "#a9b8c6"; font.pixelSize: 16 }
    GridLayout {
        columns: 2
        Layout.fillWidth: true
        Repeater {
            model: ["GREEN", "IMEMORY", "BOOST", "PROGRAM"]
            PanelButton {
                objectName: "boilerMode_" + modelData
                text: Ui.mode(modelData)
                checkable: true
                checked: root.selectedMode === modelData
                Layout.fillWidth: true
                Layout.preferredWidth: 1
                Layout.preferredHeight: 56
                font.pixelSize: 15
                onClicked: root.selectedMode = modelData
            }
        }
    }
    Connections {
        target: backend
        function onDeviceSettingsReceived(kind, room, values) {
            if (!root.opened || kind !== "boiler") return
            root.temperatureEdited = false
            temperature.value = values.target
            current.text = "Aktualnie: " + Ui.temperature(values.current)
            root.selectedMode = values.mode
            root.loaded = true
        }
        function onDeviceSettingsFailed(kind, room, message) {
            if (root.opened && kind === "boiler") root.finish(false, message)
        }
        function onBoilerSettingsFinished(success, message) { root.finish(success, message) }
    }
}
