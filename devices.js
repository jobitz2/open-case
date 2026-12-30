// Everything that differs between the two computers. Views are [x, y, z]: which side to look from.
export const DEVICES = {
  desktop: {
    data: 'desktop.json', model: 'model/pc.glb', save: 'opencase:', noun: 'PC', whole: 'Whole PC', try: 'Try heatsink…',
    title: 'Open Case: name every part of a PC', canvas: '3D model of a desktop PC.', credit: 'A made-up desktop PC, not a real brand.',
    lead: (n) => `Every piece inside a PC has a name. These ${n} are worth knowing.`,
    shadow: [2.1, 3.3], home: { at: [0, 2.35, 0], from: [-1, .34, .8], tall: 3.05, wide: 2.6 }, apart: { at: [-.75, .25, 0], tall: .75, wide: 1.5 }, closed: { from: [-.75, .22, 1], tall: 3.1, wide: 2.8 },
    views: { rear: [-.6, .32, -1], front: [-.7, .3, 1], back: [1, .3, .6], below: [-.9, -.42, .6], above: [-.7, .95, .75], glass: [-1, .36, .55] }, usual: 'glass', bySystem: { ports: 'rear' },
    byPart: { power_inlet: 'rear', power_switch: 'rear', slot_covers: 'rear', thumbscrews: 'rear', case_fans: 'front', front_panel: 'front', case_frame: 'front', side_panel: 'back', standoffs: 'back', gpu_fans: 'below', gpu_chip: 'below', vram: 'below', psu_fan: 'below', case_feet: 'below', dust_filter: 'above', power_button: 'above', front_usb_ports: 'above', platters: 'above', actuator_arm: 'above', spindle_motor: 'above', gpu_backplate: 'above' },
  },
  laptop: {
    data: 'laptop.json', model: 'model/laptop.glb', save: 'opencase:laptop:', noun: 'laptop', whole: 'Whole laptop', try: 'Try trackpad…',
    title: 'Open Case: name every part of a laptop', canvas: '3D model of an open laptop.', credit: 'A made-up laptop, not a real brand.',
    lead: (n) => `A laptop packs a whole PC under the keys. These ${n} parts are worth knowing.`,
    shadow: [3.1, 2.5], home: { at: [0, 1.5, -.35], from: [-.5, .72, 1], tall: 3, wide: 3.2 }, apart: { at: [0, 1.1, 0], tall: .95, wide: .7 }, closed: { from: [-.55, .5, 1], tall: 3, wide: 3.2 },
    views: { above: [-.3, 1, .62], screen: [-.35, .3, 1], behind: [.45, .35, -1], below: [-.35, -.9, .6], left: [-1, .5, .45], right: [1, .5, .45] }, usual: 'above', bySystem: { screen: 'screen' },
    byPart: { lid: 'behind', hinges: 'behind', bottom_cover: 'below', air_vents: 'below', rubber_feet: 'below', bottom_screws: 'below', heatsink_fins: 'above', charging_port: 'left', hdmi_port: 'left', usb_c_ports: 'left', usb_a_ports: 'right', headphone_jack: 'right', sd_slot: 'right', lock_slot: 'right', io_board: 'right' },
  },
};
