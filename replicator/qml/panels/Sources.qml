import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import Replicator.UI

// The source ledger for the water-loop audit. Every number the critic uses is listed here with its publisher and a
// link. Vendor claims are named as vendor claims; measured values win when they disagree. No model output is a source.
Popup {
    id: src
    property var workspace

    parent: Overlay.overlay
    width: Math.min(760, src.workspace ? src.workspace.width - 80 : 760)
    height: Math.min(640, src.workspace ? src.workspace.height - 80 : 640)
    x: src.workspace ? Math.round((src.workspace.width - width) / 2) - (src.parent ? src.parent.mapToItem(null, 0, 0).x : 0) : 0
    y: src.workspace ? Math.round((src.workspace.height - height) / 2) - (src.parent ? src.parent.mapToItem(null, 0, 0).y : 0) : 0
    padding: 22
    modal: true
    focus: true
    closePolicy: Popup.CloseOnEscape | Popup.CloseOnPressOutside
    Overlay.modal: Rectangle { color: Theme.scrim }
    background: Rectangle { radius: 16; color: Theme.raised; border.color: Theme.glassLine }

    component Head: Text {
        color: Theme.dim; font.pixelSize: Theme.fsTiny; font.family: Theme.sans
        font.weight: Font.DemiBold; font.letterSpacing: Theme.caps
    }
    component Para: Text {
        width: parent.width
        color: Theme.text; font.pixelSize: Theme.fs; font.family: Theme.sans
        lineHeight: 1.35; wrapMode: Text.WordWrap; textFormat: Text.StyledText
        linkColor: Theme.accentHi
        onLinkActivated: (url) => Qt.openUrlExternally(url)
    }

    contentItem: ColumnLayout {
        spacing: 10
        RowLayout {
            Layout.fillWidth: true
            Icon { name: "book"; size: 18; color: Theme.accentHi }
            Text { text: "Sources and limits"; color: Theme.text; font.pixelSize: 18
                   font.family: Theme.sans; font.weight: Font.DemiBold; Layout.leftMargin: 4 }
            Item { Layout.fillWidth: true }
            IconButton { icon: "close"; tip: "Close"; keys: "Esc"; onHit: src.close() }
        }

        ScrollView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            contentWidth: availableWidth
            clip: true
            ScrollBar.vertical.policy: ScrollBar.AsNeeded

            Column {
                width: parent.width
                spacing: 9

                Para {
                    text: "The water-loop audit is a measurement tool, not a model opinion. Each number below names "
                          + "its publisher. A vendor specification is marked as a vendor claim. A measured value wins "
                          + "when the two disagree. When a value is missing, the audit warns; it does not invent one."
                }

                Head { text: "FLOW AND PUMPS" }
                Para {
                    text: "<b>D5:</b> 1500 L/h free flow, 3.7 m shut-off head at 12 V, 23 to 30 W. "
                          + "<a href=\"https://shop.watercool.de/mediafiles/Manuals/MA_HEATKILLER_D5_PWM_PUMPS.pdf\">Watercool manual</a>, "
                          + "<a href=\"https://www.titanrig.com/ekwb-ek-loop-d5-g3-pwm-pump.html\">Titan Rig EK D5 G3</a>."
                }
                Para {
                    text: "<b>DDC:</b> 4.34 m, 517 L/h, 20 W for the 3.2/4.2. The EK DDC 4.1 is a low-power variant: "
                          + "2.6 m, 500 L/h, 6 W. "
                          + "<a href=\"https://www.alphacool.com/download/ENG_Alphacool_DDC_32_TP_PWM_datasheet.pdf\">Alphacool datasheet</a>, "
                          + "<a href=\"https://www.titanrig.com/ekwb-ek-loop-ddc-41-pwm-motor.html\">Titan Rig DDC 4.1</a>."
                }
                Para {
                    text: "<b>Flow:</b> below 60 L/h the GPU temperature climbs sharply; the CPU gain flattens "
                          + "from about 120 L/h. The audit targets 120 to 150 L/h. "
                          + "<a href=\"https://www.igorslab.de/en/related-of-volume-current-pressure-loss-and-cooling-power-on-example-of-a-gpu-waterblocks-practice-knowledge/3/\">Igor's Lab</a>."
                }

                Head { text: "RADIATORS AND HEAT" }
                Para {
                    text: "<b>Measured 120 mm radiator:</b> 142.8 W at 30 cfm and 177.1 W at 45 cfm for the original "
                          + "Black Ice; 169.2, 211.4 and 232.5 W at 30, 45 and 61 cfm for the Black Ice Pro, all at "
                          + "1.0 gpm. The audit uses 120 W per 120 mm slot at 10 K as a conservative floor. "
                          + "<a href=\"https://www.overclockers.com/black-ice-radiator/\">Overclockers</a>."
                }
                Para {
                    text: "<b>Vendor ratings are not used in the solver.</b> Hardware Labs lists 350 W per 120 mm slot "
                          + "for the 120GTS and 500 W for the 120GTR, with no delta-T or fan speed. "
                          + "<a href=\"https://hardwarelabs.com/nemesis-120gts/\">Hardware Labs</a>."
                }
                Para {
                    text: "<b>Component power, not nominal TDP:</b> RTX 5090 575 W; RTX 4090 450 W (460 to 470 W "
                          + "measured in FurMark); Ryzen 9 9950X 230 W stock PPT, 235 to 250 W with PBO. "
                          + "<a href=\"https://www.tomshardware.com/reviews/nvidia-geforce-rtx-4090-review/8\">Tom's Hardware RTX 4090</a>, "
                          + "<a href=\"https://www.tomshardware.com/pc-components/cpus/amd-ryzen-9-9950x-cpu-review/4\">9950X</a>."
                }

                Head { text: "SAFETY AND MATERIALS" }
                Para {
                    text: "<b>Coolant limit:</b> 60 C maximum working temperature and a 0.8 bar static test limit for the "
                          + "cited Alphacool copper radiators and Core 1 block. The audit treats 50 C as the quiet target, 55 C as a review line, and 60 C as the cited component limit. "
                          + "<a href=\"https://shop.alphacool.com/shop/radiatoren/120mm/14468-alphacool-nexxxos-hpe-30-full-copper-120mm-radiator\">Alphacool HPE</a>."
                }
                Para {
                    text: "<b>G1/4:</b> ISO 228 parallel thread, 13.157 mm major diameter, 1.337 mm pitch, 19 TPI. Keep "
                          + "engagement at or below 5 mm on the cited Alphacool HPE port. "
                          + "<a href=\"https://www.engineersedge.com/hardware/iso-external-pipe-thrds.htm\">ISO 228 table</a>."
                }
                Para {
                    text: "<b>Metals:</b> do not mix aluminium with bare or plated copper, brass or nickel, and do not "
                          + "use silver with nickel. <a href=\"https://koolance.com/quick-disconnect-no-spill-coupling-female-threaded-g1-4-qd3-ftg4\">Koolance warning</a>."
                }

                Head { text: "REAL CAD, AND WHAT MAY SHIP" }
                Para {
                    text: "<b>Alphacool 3D Center</b> publishes real STEP and STL for blocks, radiators, fittings, pumps "
                          + "and reservoirs. It is vendor copyright, so Replicator may use a file locally but may not ship it. "
                          + "<a href=\"https://3dcenter.alphacool.com/\">3dcenter.alphacool.com</a>."
                }
                Para {
                    text: "<b>McMaster-Carr</b> publishes STEP, SLDPRT and X_T, but its terms forbid passing models to "
                          + "third parties. <b>Noctua</b> publishes STEP with no redistribution and a simplified impeller. "
                          + "Neither is bundled."
                }
                Para {
                    text: "<b>Safe to bundle:</b> NASA 3D Resources (public domain), cobanov/mini-pc-case (MIT) and "
                          + "Framework-Laptop-13 (CC-BY-4.0, remove logos). GrabCAD needs an account and usually forbids "
                          + "commercial redistribution."
                }
                Para {
                    text: "<b>EKWB, Watercool, Hardware Labs, Bitspower, Koolance, Titan Rig and Optimus</b> publish PDF "
                          + "drawings or catalogues, not public CAD. A PDF drawing is not a CAD model, and this app does "
                          + "not call it one."
                }

                Head { text: "WHAT THIS AUDIT DOES NOT CLAIM" }
                Para {
                    text: "No watts-per-120-mm table across 800/1200/1800 rpm and 5/10/15 C. No absolute block, radiator "
                          + "or fitting pressure drop. No minimum bend radius or softening point for PETG, acrylic or glass. "
                          + "No push/pull gain, paste thickness, mounting torque, clog rate or parallel flow split. "
                          + "No claim that a generated part is a vendor CAD model."
                }
                Para {
                    text: "Full source list, conditions and the CAD licence table are in the source package: "
                          + "<i>docs/COOLING-SOURCES.md</i> and <i>docs/CAD-SOURCES.md</i>."
                }
            }
        }
    }
}
