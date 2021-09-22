/**
 * Registry for Names, used to keep track of used indices and 
 * provide new indices
 */
export class NameRegistry {
    /**
     * Lookup map of used indices per name
     */
    private names: Map<string, Set<number>> = new Map();

    /**
     * Creates a new Name based on newName and makes oldName available
     * 
     * @param oldName the currently used name, will be made available
     * @param newName the new name
     * @param keepIndex if true, the index contained in newName will be kept
     * @returns a new Name
     */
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

    /**
     * Remvoes trailing and leading whitespace
     * and extracts the index from the name
     * 
     * @param name the name to escape
     * @returns the Name created based on name
     */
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

    /**
     * Finds the next free index of a name
     * 
     * @param name the name to serach for
     * @returns the next available index
     */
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

/**
 * A name which consists of an internal name and an index
 */
export interface Name {
    /**The real name */
    name: string,
    /**A counter used when multiple Nodes use the same name */
    index: number
}

/**
 * Converts a Name to a string
 * If index is greater than 1, _index is added to the name.
 * Otherwise name is returned
 * 
 * @param name the Name to convert
 * @returns the creates string
 */
export function nameToString(name: Name): string {
    if (name.index > 1) {
        return `${name.name}_${name.index}`;
    } else {
        return name.name;
    }
}