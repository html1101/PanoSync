import { WebSocket } from "ws";
import { EventEmitter } from "events";
import { promisify } from "util";

import fs from 'fs';
import client from 'http';

function downloadImage(url, filepath) {
    client.get(url, (res) => {
        res.pipe(fs.createWriteStream(filepath));
    });
}

const IP = "10.20.30.18";
const pause = promisify((a, f) => setTimeout(f, a));


const connectToSocket = (ip: string): Promise<EventEmitter> => {
    // Create websocket emitter
    return new Promise((res) => {
        const emitter = new EventEmitter();
        const ws = new WebSocket(`ws://${ip}:${process.env.PORT || 5173}/wsapi`);
        ws.on("message", (msg) => {
            emitter.emit('message', JSON.parse(msg.toString()));
        });
        emitter.on("send_msg", msg => {
            ws.send(msg);
        })
        ws.on('open', () => {
            res(emitter);
        });
    });
}

  /**
   * Function to take a degree value and transform it into
   * a hex command containing the resulting absolute coordinates.
   * @param pan
   * @param tilt
   * @returns Hex command with absolute coordinates
   */
export const degToCoord = (
    pan: number,
    tilt: number,
    panSpeed?: number,
    tiltSpeed?: number
  ) => {
    let scaledPan = 0;
    let scaledTilt = 0;
  
    // If we don't specify a pan or tilt,
    // decide one based on the scale values we're using
    if (panSpeed === undefined) {
      panSpeed = Math.round(((pan + 170) / 340) * 24);
    }
    if (tiltSpeed === undefined) {
      tiltSpeed = Math.round(((tilt + 30) / 120) * 20);
    }
  
    if (tilt < 0) {
      scaledTilt =
        (tilt / 30) * 429 + ((tilt + 15) / 15) * (tilt > -15 ? 2 : 1) + 65534;
    } else if (tilt > 0) {
      scaledTilt = (tilt / 90) * 1296;
    }
  
    if (pan < 0) {
      scaledPan = (pan / 170) * 2446 + ((pan + 170) / 170) * 2 + 65534;
    } else if (pan > 0) {
      scaledPan = (pan / 170) * 2446 + (pan / 170) * 2;
    }
  
    // Convert to hex values
    return [scaledPan, scaledTilt, Math.round(panSpeed), Math.round(tiltSpeed)];
};

let pt = 1;
let points: ({x: number, y: number})[] = [];
let position = { x: -170, y: 90 };

const moveAndLocation = async () => {
    const messages = await connectToSocket(IP);
    const [pan, tilt] = degToCoord(position.x, position.y);
    let pan_hex = Math.round(pan).toString(16).padStart(4, '0')
    let tilt_hex = Math.round(tilt).toString(16).padStart(4, '0')
    console.log("position", pan, tilt);

    await fetch(`http://${IP}/cgi-bin/ptzctrl.cgi?ptzcmd&abs&24&20&${pan_hex}&${tilt_hex}`);
    await pause(200);

    position.x += 55.5;
    if(position.x > 170) {
        if(position.x > 170 && position.y <= -30) process.exit(0);
        position.x = -170;
        position.y -= 34.1;
    }

    let movement = { x: 0xffff1, y: 0xffff1 };

    const func = async ({ x, y }) => {
        // If pan/tilt doesn't change we've finished moving
        if(movement.x === x && movement.y === y) {
            console.log("Finished moving, ending!");
            messages.removeListener("message", func);
            await pause(400);
            console.log(`Got position: ${x}, ${y}`);

            // Now get a snapshot
            downloadImage(`http://${IP}/snapshot.jpg`, `images/image-${pt}.jpg`);
            points.push(movement);
            fs.writeFileSync("imagePositions.json", JSON.stringify(points, null, 4));
            pt++;
        
            moveAndLocation();
            return;
        }
        movement.x = x;
        movement.y = y;
    }
    messages.on("message", func);
}

moveAndLocation();