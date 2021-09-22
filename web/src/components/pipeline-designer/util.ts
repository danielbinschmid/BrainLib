import { Node } from "@baklavajs/core"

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

/**
 * Converts a name in an input interface name
 * Input interface have a trailing space character
 * to safely distinguish them from output interfaces
 * 
 * @param name the name of the input interface
 * @returns name with a trailing space character
 */
export function toInputInterfaceName(name: string): string {
    return name + " ";
}

/**
 * Converts a name in an output interface name
 * Output interface have a leading space character
 * to safely distinguish them from input interfaces
 * 
 * @param name the name of the output interface
 * @returns name with a leading space character
 */
export function toOutputInterfaceName(name: string): string {
    return " " + name;
}

/**
 * Converts an input interface name back to the original name
 * by removing the trailing space character
 * 
 * @param name the internal input interface name
 * @returns name without the trailing space character
 */
export function fromInputInterfaceName(name: string): string {
    return name.slice(0, -1);
}

/**
 * Converts an output interface name back to the original name
 * by removing the leading space character
 * 
 * @param name the internal output interface name
 * @returns name without the leading space character
 */
export function fromOutputInterfaceName(name: string): string {
    return name.substring(1);
}