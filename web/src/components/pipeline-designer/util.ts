import { NodeSchema } from "@/data/NodeSchema";
import { Node } from "@baklavajs/core"
import axios from "axios";


export function positionOfNode(node: Node): { x: number, y: number } {
    const position = (node as any).position;
    return {
        x: position.x,
        y: position.y
    }
}

export async function getNodeSchema(name: string): Promise<NodeSchema> {
    const response = await axios.get(`/api/node-schemas/${name}`);
    return response.data;
}

export function partition<T, S>(array: T[], filter: (item: T) => S): Map<S, T[]> {
    const result = new Map<S, T[]>();
    for (const item of array) {
        const category = filter(item);
        const categoryList = result.get(category);
        if (categoryList != undefined) {
            categoryList.push(item);
        } else {
            result.set(category, [item]);
        }
    }
    return result;
}

export function toInputInterfaceName(name: string): string {
    return name + " ";
}

export function toOutputInterfaceName(name: string): string {
    return " " + name;
}

export function fromInputInterfaceName(name: string): string {
    return name.slice(0, -1);
}

export function fromOutputInterfaceName(name: string): string {
    return name.substring(1);
}