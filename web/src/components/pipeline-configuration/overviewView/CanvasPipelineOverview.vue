<template>
    <v-container>
        <canvas :id="'canvas' + configIndex"  :width="canvasWidth" :height="canvasHeight" />
    </v-container>
</template>

<script lang="ts">
import Vue from "vue";
import { Component, Prop, Watch } from "vue-property-decorator";
import { Position, PositionsVertical } from "@/data/Position"
import {BooleanList} from "@/data/ConfigData";
import { config } from "vue/types/umd";
@Component({
    name: "canvas-pipeline-overview",
    components:  {},
})

export default class CanvasPipelineOverview extends Vue {
    @Prop()
    private canvasWidth!: number;

    @Prop()
    private metaNodeNames!: string[];

    @Prop()
    private paramValuesInfoConfigSpecific!: any[]

    @Prop()
    private configIndex!: number;
    private dotRadius = 8;
    private dotLineWidth = 1;
    private lineWidth = 1;
    private hoverLineWidth = 2;
    private hoverLineColour = "red";
    private defaultStrokeStyle = "#00BFFF";

    private metaNodeDotsHorizonzalPadding = 80;
    private metaNodeOffsets:  number[] = [];
    private dotPositions: PositionsVertical[] = [];
    private metaNodeWidth = 0;
    private canvasHeight = 200;

    private simplifyVisualization = true;


    private canvas!: HTMLCanvasElement;

    private context!: CanvasRenderingContext2D;

    mounted(): void {
        let id: string = 'canvas' + this.configIndex;
        this.canvas = document.getElementById(id) as
                 HTMLCanvasElement;
        let ctxLocal = this.canvas.getContext("2d");
        if (ctxLocal != null) {
            this.context = ctxLocal;
        } 

        this.metaNodeWidth = this.canvasWidth / this.paramValuesInfoConfigSpecific.length;
        for (var i = 0; i < this.paramValuesInfoConfigSpecific.length; i++) {
            var offset = i* this.metaNodeWidth;
            this.metaNodeOffsets.push(offset);
        }
        this.draw();
    }

    draw(): void {
        for (var k = 0; k < this.metaNodeOffsets.length - 1; k++) {
            var offset = this.metaNodeOffsets[k];
            this.drawDottedLine({x:offset + this.metaNodeWidth, y:0},{x:offset + this.metaNodeWidth, y:this.canvasHeight});
        }

        // TODO: fix double dot draw
        for (var metaNodeIndex = 0;  metaNodeIndex < this.metaNodeOffsets.length; metaNodeIndex++) {
            let configValues: BooleanList[] = []
            for (var configParam = 0; configParam < this.paramValuesInfoConfigSpecific[metaNodeIndex].length; configParam++) {
                var ln = this.paramValuesInfoConfigSpecific[metaNodeIndex][configParam].length;
                let isUndefinedList: boolean[] = [];
                for (let configValue of this.paramValuesInfoConfigSpecific[metaNodeIndex][configParam]) {
                    if (configValue == undefined){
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
                configValues.push({booleans:[true]});
            } 
            let metaNodePositionsVertical: PositionsVertical[] = this.drawDots(configValues, this.metaNodeWidth, this.canvasHeight, this.metaNodeOffsets[metaNodeIndex], this.metaNodeDotsHorizonzalPadding, this.metaNodeDotsHorizonzalPadding);
            // } end TODO
            for (let vertPos of metaNodePositionsVertical){
                this.dotPositions.push(vertPos);
            }
            if (metaNodePositionsVertical.length > 0){
                for (var i = 0; i < this.dotPositions[0].positions.length; i++){
                    this.drawLines({x:0, y: i}, false, true, false);
                }
            }
        }

        // TODO: fix
        for (metaNodeIndex = 0;  metaNodeIndex < this.metaNodeOffsets.length; metaNodeIndex++) {
            let configValues: BooleanList[] = []
            for (configParam = 0; configParam < this.paramValuesInfoConfigSpecific[metaNodeIndex].length; configParam++) {
                ln = this.paramValuesInfoConfigSpecific[metaNodeIndex][configParam].length;
                let isUndefinedList: boolean[] = [];
                for (let configValue of this.paramValuesInfoConfigSpecific[metaNodeIndex][configParam]) {
                    if (configValue == undefined){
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
            let metaNodePositionsVertical: PositionsVertical[] = this.drawDots(configValues, this.metaNodeWidth, this.canvasHeight, this.metaNodeOffsets[metaNodeIndex], this.metaNodeDotsHorizonzalPadding, this.metaNodeDotsHorizonzalPadding);
        }
    }

    drawDots(configValues: BooleanList[], w: number, h: number, topLevelXOffset: number, paddingLeft = 0, paddingRight = 0, topLevelYOffset = 0): PositionsVertical[] {
        let positionsVertical: PositionsVertical[] = [];
        w = w - paddingLeft - paddingRight;
        for (var configValueIndex = 0; configValueIndex < configValues.length; configValueIndex++) {
            var configDotXPos = topLevelXOffset + paddingLeft + (w/ configValues.length) * (configValueIndex + 0.5);  
            var noConfigValues = configValues[configValueIndex].booleans.length;
            let positionsForConfigParam: Position[] = []
            for (var i = 0; i < noConfigValues; i++) {
                var configDotYOffset = topLevelYOffset + (h / noConfigValues) * ( i + 0.5);
                this.context.beginPath();
                this.context.arc(configDotXPos, configDotYOffset, this.dotRadius, 0, 2 * Math.PI);
                this.context.lineWidth = this.dotLineWidth;
                if (configValues[configValueIndex].booleans[i]) {
                    this.context.strokeStyle = "red";
                    this.context.fillStyle = "red"; 
                }else {
                    this.context.strokeStyle = "black";
                    this.context.fillStyle = "white";   
                }
                
                this.context.fill();
                this.context.stroke();
                let pos: Position = {x: configDotXPos, y: configDotYOffset};
                positionsForConfigParam.push(pos)
            }
            positionsVertical.push({positions: positionsForConfigParam});
        }
        return positionsVertical;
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
            let vertPosRight: PositionsVertical = this.dotPositions[dotIndex.x + 1]; 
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
        this.context.setLineDash([4, 10])
        this.context.beginPath();
        this.context.moveTo(startPos.x, startPos.y);
        this.context.lineTo(endPos.x, endPos.y);
        this.context.stroke();
        this.context.setLineDash([0])
    }
}
</script>

<style scoped>
.canvas {
    height: 100%;
}
</style>