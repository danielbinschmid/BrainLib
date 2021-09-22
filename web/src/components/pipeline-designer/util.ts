import { Node } from "@baklavajs/core"
import * as api from "@/data/api" ;

/**
 * Gets a copy of the position of a Node
 * 
 * @param node the Node to get the position of
 * @returns the position of node
 */
export function positionOfNode(node: Node): { x: number, y: number } {
    const position = (node as any).position;
    return {
        x: position.x,
        y: position.y
    }
}

const nbsp = "\u00A0";
const zwsp = "\u200b";

/**
 * Removes non-breaking spaces points and zero-width spaces from the input
 * 
 * @param value The string to escapoe
 * @returns The escaped string
 */
function escape(value: string): string {
    return value.replace(nbsp, "").replace(zwsp, "");
}

/**
 * Converts a name in an input interface name
 * Input interface have a trailing space character
 * to safely distinguish them from output interfaces
 * 
 * @param variable the input variable
 * @returns name with a trailing space character
 */
export function toInputInterfaceName(variable: api.Variable): string {
    return `${escape(variable.identifier)}:${nbsp}${escape(variable.type)}`;
}

/**
 * Converts a name in an output interface name
 * Output interface have a leading space character
 * to safely distinguish them from input interfaces
 * 
 * @param variable the output variable
 * @returns name with a leading space character
 */
export function toOutputInterfaceName(variable: api.Variable): string {
    return `${escape(variable.identifier)}:${nbsp}${escape(variable.type)}${zwsp}`;
}

/**
 * Converts an interface name back to the original name
 * by removing the type information
 * 
 * @param name the internal input interface name
 * @returns name type information
 */
export function fromInterfaceName(name: string): string {
    return name.substring(0, name.indexOf(`:${nbsp}`));
}

export const nodeInterfaceName = zwsp;