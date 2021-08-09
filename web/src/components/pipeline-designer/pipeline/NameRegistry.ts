export class NameRegistry {
    private names: Map<string, Set<number>> = new Map();

    public updateName(oldName: Name | undefined, newName: string, keepIndex = false): Name {
        if (oldName != undefined) {
            const indices = this.names.get(oldName.name);
            indices?.delete(oldName.index);
            if (indices != undefined && indices.size == 0) {
                this.names.delete(oldName.name);
            }
        }
        const name = this.escapeName(newName);
        if (!this.names.has(name.name)) {
            this.names.set(name.name, new Set());
        }
        const indices = this.names.get(name.name)!;
        const index = keepIndex ? name.index : this.findIndex(name.name);
        indices.add(index);
        return {
            name: name.name,
            index: index
        };
    }

    private escapeName(name: string): Name {
        name = name.replace(/^\s+/, "");
        name = name.replace(/\s+$/, "");
        const indexString = name.match(/_(\d+)$/)?.[1];
        name = name.replace(/_(\d+)$/, "");
        return {
            name: name,
            index: indexString ? parseInt(indexString) : 1
        };
    }

    private findIndex(name: string) {
        const indices = this.names.get(name);
        if (indices == undefined) {
            return 1;
        } else {
            let i = 1;
            while (indices.has(i)) {
                i++;
            }
            return i;
        }
    }
}

export interface Name {
    name: string,
    index: number
}

export function nameToString(name: Name): string {
    if (name.index > 1) {
        return `${name.name}_${name.index}`;
    } else {
        return name.name;
    }
}