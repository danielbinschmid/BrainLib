<template>
    <div>
        <canvas :id="'canvas' + configIndex"  :width="canvasWidth" :height="canvasHeight" />
    </div>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { Position, PositionsVertical } from "@/data/Position"
import {BooleanList, ConfigBooleans, PositionBool, PositionBoolsVertical, PositionBoolsMetaNode} from "@/data/ConfigData";

@Component({
    name: "canvas-pipeline-overview",
    components:  {},
})

export default class CanvasPipelineOverview extends Vue {
    /**
     * the width of the canvas
     */
    @Prop()
    private canvasWidth!: number;

    /**
     * Meta node names, can be displayed if needed
     */
    @Prop()
    private metaNodeNames!: string[];

    /**
     * the parameter values of a specific configuration cross product
     */
    @Prop()
    private paramValuesInfoConfigSpecific!: any[]

    /**
     * The config index of the configuration cross product, needed to uniquely identify canvas
     */
    @Prop()
    private configIndex!: number;

    /**
     * Radius of the dot circles
     */
    private dotRadius = 8;

    /**
     * boundary line width of the dot circles
     */
    private dotLineWidth = 1;

    /**
     * line width of the links between the nodes
     */
    private lineWidth = 1;

    /**
     * line width of the links if hovered
     */
    private hoverLineWidth = 2;

    /**
     * line colour of the links if hovered
     */
    private hoverLineColour = "red";

    /**
     * default styling of the stroke
     */
    private defaultStrokeStyle = "#00BFFF";

    /**
     * horizontal padding to the left and right
     */
    private metaNodeDotsHorizonzalPadding = 80;

    /**
     * Vertical padding to the top and bottom
     */
    private verticalPadding = 20;

    /**
     * offsets of the meta node subcanvas
     */
    private metaNodeOffsets:  number[] = [];

    /**
     * The positions of the dots
     */
    private dotPositions: PositionBoolsVertical[] = [];

    /**
     * width of the meta node subcanvas, is set in mounted in dependence of the canvas width divided by the number of meta nodes
     */
    private metaNodeWidth = 0;

    /**
     * height of the canvas
     */
    private canvasHeight = 200;

    /**
     * canvas element
     */
    private canvas!: HTMLCanvasElement;

    /**
     * rendering context element
     */
    private context!: CanvasRenderingContext2D;


    private isMouseOnCanvas!: boolean;


    /**
     * Re-draw if theme changes.
     */
    @Watch("$vuetify.theme.dark")
    onChangeTheme() {
        this.draw();
    }

    /**
     * Called on mount
     */
    mounted(): void {
        // get context
        let id: string = 'canvas' + this.configIndex;
        this.canvas = document.getElementById(id) as
                 HTMLCanvasElement;
        let ctxLocal = this.canvas.getContext("2d");
        if (ctxLocal != null) {
            this.context = ctxLocal;
        } 

        // set meta node width = canvas width / number of meta nodes and initialize subcanvas parameter
        this.metaNodeWidth = this.canvasWidth / this.paramValuesInfoConfigSpecific.length;
        for (var i = 0; i < this.paramValuesInfoConfigSpecific.length; i++) {
            var offset = i* this.metaNodeWidth;
            this.metaNodeOffsets.push(offset);
        }
        this.posBoolsMetaNode = [];
        this.configBoolsForMetaNode = [];
        for (var metaNodeIndex = 0;  metaNodeIndex < this.metaNodeOffsets.length; metaNodeIndex++) {
            let configValues: BooleanList[] = this.getConfigBools(metaNodeIndex);
            let metaNodePositionsVertical = this.calcPosOfDots(configValues, this.metaNodeWidth, this.canvasHeight, this.metaNodeOffsets[metaNodeIndex], this.metaNodeDotsHorizonzalPadding, this.verticalPadding);
            this.posBoolsMetaNode.push({posBoolsVertical: metaNodePositionsVertical});
            this.configBoolsForMetaNode.push({configValues: configValues});
            for (let vertPos of metaNodePositionsVertical){
                this.dotPositions.push(vertPos);
            }
        }

        
        this.draw();

        this.canvas.addEventListener('mousedown', this.onMouseClick);

        this.canvas.addEventListener('mousemove', this.onMouseMove);

        this.canvas.addEventListener('mouseout', this.onMouseOut);

        this.canvas.addEventListener('mouseenter', this.onMouseEnter);
    }

    private onMouseEnter(): void {
        this.isMouseOnCanvas = true;
        this.draw();
    }
    private onMouseOut(): void {
        this.isMouseOnCanvas = false;
        this.draw();
    }
    /**
     * Called, if the mouse is clicked while the mouse is on canvas
     */
    private onMouseClick(): void {
        var metaNodeIndex = Math.floor(this.mousePosOnCanvas.x / this.metaNodeWidth);
        this.$emit("metaNodeClicked", metaNodeIndex);
    }

    /**
     * mouse pos, not adjusted to the canvas
     */
    private mousePos: Position = {x: 0, y: 0};
    
    /**
     * Called if the mouse moves on canvas
     */
    private onMouseMove: { (event: MouseEvent): void } = (event: MouseEvent) => {
        this.mousePos.x = event.clientX;
        this.mousePos.y = event.clientY;
        this.checkIfRedraw();
    }

    private checkIfRedraw(): void {
        var subCanvas = Math.floor(this.mousePosOnCanvas.x / this.metaNodeWidth) ;
        if (subCanvas != this.currentMetaNodeSubCanvas) {
            this.currentMetaNodeSubCanvas = Math.floor(this.mousePosOnCanvas.x / this.metaNodeWidth);
            this.draw();
        }
    }

    private currentMetaNodeSubCanvas!: number;

    /**
     * Getter for the mouse pos relative to the canvas
     */
    private get mousePosOnCanvas(): Position {
        let rect = this.canvas.getBoundingClientRect();
        return {
            x: Math.round(this.mousePos.x - rect.left),
            y: Math.round(this.mousePos.y - rect.top)
        }
    }

    /**
     * Initialize a boolean list for a meta node, which consists of the information whether the config dots are undefined or not
     */
    getConfigBools(metaNodeIndex: number): BooleanList[] {
        let configValues: BooleanList[] = []
        for (var configParam = 0; configParam < this.paramValuesInfoConfigSpecific[metaNodeIndex].length; configParam++) {
            let isUndefinedList: boolean[] = [];
            for (let configValue of this.paramValuesInfoConfigSpecific[metaNodeIndex][configParam]) {
                if (configValue == undefined || configValues === null){
                    isUndefinedList.push(true);
                }else{
                    isUndefinedList.push(false);
                }
            }
            if (!(isUndefinedList.length== 1 && !isUndefinedList[0])){
                configValues.push({booleans: isUndefinedList});
            }   
        }
        if (configValues.length == 0){
            configValues.push({booleans:[false]});
        }
        return configValues;
    }

    private configBoolsForMetaNode: ConfigBooleans[] = [];

    private posBoolsMetaNode: PositionBoolsMetaNode[] = [];
    /**
     * Draws the elements on the canvas
     */
    draw(): void {
        // draw divider between meta node subcanvas
        this.drawMetaNodeHover();
        for (var k = 0; k < this.metaNodeOffsets.length - 1; k++) {
            const offset = this.metaNodeOffsets[k];
            this.drawDottedLine({x:offset + this.metaNodeWidth, y:0},{x:offset + this.metaNodeWidth, y:this.canvasHeight});
        }

        for (var metaNodeIndex = 0;  metaNodeIndex < this.metaNodeOffsets.length; metaNodeIndex++) {
            if (this.posBoolsMetaNode[metaNodeIndex].posBoolsVertical.length > 0){
                for (var i = 0; i < this.dotPositions[0].positions.length; i++){
                    this.drawLines({x:0, y: i}, false, true, false);
                }
            }
        }

        for (metaNodeIndex = 0;  metaNodeIndex < this.metaNodeOffsets.length; metaNodeIndex++) {
            this.drawDots(this.posBoolsMetaNode[metaNodeIndex].posBoolsVertical);
        }
    }

    drawMetaNodeHover(): void {
        this.context.beginPath();
        // first draw background
        if (!this.$vuetify.theme.dark) {
            this.context.fillStyle = "#FFFFFF";
        }else {
            this.context.fillStyle = "#171717";
        }
        this.context.fillRect(0, 0, this.canvasWidth, this.canvasWidth);
        
        // then draw hover, if mouse is on canvas
        if (this.isMouseOnCanvas) {
            if (!this.$vuetify.theme.dark) {
                this.context.fillStyle = "#E7ECEF";
            }else {
                this.context.fillStyle = "#2c2c2c";
            }
            var metaNodeIndex = Math.floor(this.mousePosOnCanvas.x / this.metaNodeWidth);
            this.context.fillRect(this.metaNodeOffsets[metaNodeIndex], 0, this.metaNodeWidth, this.canvasHeight);
        }
        this.context.stroke();
    }

    /**
     * Draws the dots in a meta node subcanvas
     * 
     * @param configValues - contains the information which configuration values are undefined and which not
     * @param w - the width of the meta node sub-canvas
     * @param h - the height of the meta node sub-canvas
     * @param topLevelXOffset - the x - offset of the meta node sub-canvas
     * @param paddingLeft - the minimum padding to the left of the drawn dots
     * @param paddingRight - the minimum padding to the right of the drawn dots
     * @param topLevelYOffset - the y - offset of the meta node sub-canvas (essentially is zero but could be used if needed)
     * @returns the positions of the drawn dots
     */
    calcPosOfDots(configValues: BooleanList[], w: number, h: number, topLevelXOffset: number, paddingHorizontal = 0, paddingVertical = 0, topLevelYOffset = 0): PositionBoolsVertical[] {
        let positionsVertical: PositionBoolsVertical[] = [];
        w = w - 2 * paddingHorizontal;
        h = h - 2 * paddingVertical;
        for (var configValueIndex = 0; configValueIndex < configValues.length; configValueIndex++) {
            var configDotXPos = topLevelXOffset + paddingHorizontal + (w/ configValues.length) * (configValueIndex + 0.5);  
            var noConfigValues = configValues[configValueIndex].booleans.length;
            let positionsForConfigParam: PositionBool[] = [];
            for (var i = 0; i < noConfigValues; i++) {
                var configDotYOffset = topLevelYOffset + paddingVertical + (h / noConfigValues) * ( i + 0.5);
                let pos: PositionBool = {x: configDotXPos, y: configDotYOffset, bool: configValues[configValueIndex].booleans[i]};
                positionsForConfigParam.push(pos)
            }
            positionsVertical.push({positions: positionsForConfigParam});
        }
        return positionsVertical;
    }


    /**
     * Draws the dots in a meta node subcanvas
     * 
     */
    drawDots(posOfDots: PositionBoolsVertical[]): void {
        for (const positionVertical of posOfDots){
            for (const position of positionVertical.positions) {
                this.context.beginPath();
                this.context.lineWidth = this.dotLineWidth;
                if (position.bool) {
                    this.context.strokeStyle = "red";
                    this.context.fillStyle = "red"; 
                }else {
                    this.context.strokeStyle = "black";
                    this.context.fillStyle = "white";   
                }
                this.context.arc(position.x, position.y, this.dotRadius, 0, 2 * Math.PI);   
                this.context.fill();
                this.context.stroke();
            }
        }
    }

    drawLines(dotIndex: Position, left = true, right = true, hover = false): void {
        //draw left of param recursively
        let startPosX: Position = {x: this.dotPositions[dotIndex.x].positions[dotIndex.y].x, y: this.dotPositions[dotIndex.x].positions[dotIndex.y].y};
        if (dotIndex.x > 1 && left) {
            let vertPosLeft: PositionsVertical = this.dotPositions[dotIndex.x - 1]; 
            var yDotLeftIndex = 0;
            for (let pos of vertPosLeft.positions) {
                this.context.beginPath();
                this.context.moveTo(startPosX.x, startPosX.y);
                this.context.lineTo(pos.x, pos.y);
                if (hover) {
                    this.context.lineWidth = this.hoverLineWidth;
                    this.context.strokeStyle = this.defaultStrokeStyle;
                }else{
                    this.context.lineWidth = this.lineWidth;
                    this.context.strokeStyle = this.hoverLineColour;
                }
                this.context.stroke();

                if (dotIndex.x > 2) {
                    this.drawLines({x: dotIndex.x - 1, y:yDotLeftIndex},true, false, hover);
                }
                yDotLeftIndex++;
            }
        }

        if (dotIndex.x < this.dotPositions.length - 1 && right) {
            let vertPosRight: PositionBoolsVertical = this.dotPositions[dotIndex.x + 1]; 
            var yDotIndex = 0;
            for (let pos of vertPosRight.positions) {
                this.context.beginPath();
                this.context.moveTo(startPosX.x, startPosX.y);
                this.context.lineTo(pos.x, pos.y);
                if (!hover) {
                    this.context.lineWidth = this.hoverLineWidth;
                    this.context.strokeStyle = this.defaultStrokeStyle;
                }else{
                    this.context.lineWidth = this.lineWidth;
                    this.context.strokeStyle = this.hoverLineColour;
                }
                this.context.stroke();

                if (dotIndex.x < this.dotPositions.length - 2) {
                    this.drawLines({x: dotIndex.x + 1, y:yDotIndex},false, true, hover);
                }
                yDotIndex++;
            }
        }
        //draw right of param
    }

    drawDottedLine(startPos: Position, endPos: Position): void {
        if (!this.$vuetify.theme.dark) {
            this.context.strokeStyle = "#000000";
        } else {
            this.context.strokeStyle = "#FFFFFF";
        }
        this.context.setLineDash([4, 10])
        this.context.beginPath();
        this.context.moveTo(startPos.x, startPos.y);
        this.context.lineTo(endPos.x, endPos.y);
        this.context.stroke();
        this.context.setLineDash([0])
    }
}
</script>