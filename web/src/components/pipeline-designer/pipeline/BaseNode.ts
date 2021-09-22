import { Node } from "@baklavajs/core";
import { Name, nameToString } from "./NameRegistry";

/**
 * Node which supports a set of InputInterfaces and OutputInterfaces
 * which are marked as errorInterfaces
 */
export abstract class BaseNode extends Node {
    /**
     * Name of InputInterfaces which are marked as error InputInterfaces
     */
    public errorInputInterfaces: Set<string> = new Set();
    /**
     * Name of OutputInterfaces which are marked as error OutputInterfaces
     */
    public errorOutputInterfaces: Set<string> = new Set();
}

/**
 * Node which has a type, which is validated with a function before it is updated
 */
export class NamedNode extends BaseNode {

    /**
     * Type of the Node
     */
    public type: string;

    /**
     * Current name of the Node
     */
    private _name: Name;

    /**
     * Function which is called when the node is renamed and generates a 
     * new name
     * Takes the oldName and a newName as input and returns the new name
     */
    private updateName: (oldName: Name, newName: string) => Name;

    /**
     * Sets a flag which shows the view that this node can be reanamed
     */
    public canEditName = true;

    /**
     * Checks if this Node can be removed
     */
    public get canBeRemoved(): boolean {
        return false;
    }

    /**
     * Gets the name in string form
     */
    public get name(): string {
        return nameToString(this._name);
    }

    /**
     * Update the name using updateName
     */
    public set name(value: string) {
        this._name = this.updateName(this._name, value);
    }

    /**
     * Creates a new NamedNode
     * @param type The type of the node
     * @param name The current name of the node
     * @param updateName Function called when the node is renamed
     */
    public constructor(type: string, name: Name, updateName: (oldName: Name, newName: string) => Name) {
        super();
        this.type = type;
        this._name = name;
        this.updateName = updateName;
    }
}