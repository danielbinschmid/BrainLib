export interface IResolvedDomElements {
    node: HTMLElement|null;
    interface: HTMLElement|null;
    port: HTMLElement|null;
}

export function getDomElementOfNode(node: any): HTMLElement|null {
    return document.getElementById(node.id);
}

export default function getDomElements(ni: any): IResolvedDomElements {

    const nodeDOM = document.getElementById(ni.parent.id);
    const interfaceDOM = document.getElementById(ni.id);
    const portDOM = interfaceDOM?.getElementsByClassName("__port");

    return {
        node: nodeDOM,
        interface: interfaceDOM,
        port: (portDOM && portDOM.length > 0) ? portDOM[0] as HTMLElement : null
    };

}