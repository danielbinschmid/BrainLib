import { Node } from "@baklavajs/core";
import { Name, nameToString } from "./NameRegistry";

export abstract class ErrorNode extends Node {
    public errorInputInterfaces: Set<string> = new Set();
    public errorOutputInterfaces: Set<string> = new Set();
}

export class BaseNode extends ErrorNode {

    public type: string;

    constructor(public name: string) {
        super();
        this.type = name
    }
}

export class NamedNode extends ErrorNode {
    public type: string;
    private _name: Name;
    private updateName: (oldName: Name, newName: string) => Name;
    public canEditName = true;

    public get name(): string {
        return nameToString(this._name);
    }

    public set name(value: string) {
        this._name = this.updateName(this._name, value);
    }

    constructor(type: string, name: Name, updateName: (oldName: Name, newName: string) => Name) {
        super();
        this.type = type;
        this._name = name;
        this.updateName = updateName;
    }
}