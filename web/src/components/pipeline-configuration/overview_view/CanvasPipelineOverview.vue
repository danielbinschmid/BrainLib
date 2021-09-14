<template>
    <v-container>
        <canvas :id="'canvas' + config_index"  :width="canvasWidth" :height="canvasHeight" />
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
    private meta_node_names!: string[];

    @Prop()
    private param_values_info_config_specific!: any[]

    @Prop()
    private config_index!: number;
    private dot_radius = 8;
    private dot_line_width = 1;
    private line_width = 1;
    private hover_line_width = 2;
    private hover_line_colour = "red";
    private default_stroke_style = "#00BFFF";

    private meta_node_dots_horizonzal_padding = 80;
    private meta_node_offsets:  number[] = [];
    private dot_positions: PositionsVertical[] = [];
    private meta_node_width = 0;
    private canvasHeight = 200;

    private simplify_visualization = true;


    private canvas!: HTMLCanvasElement;

    private context!: CanvasRenderingContext2D;

    mounted(): void {
        let id: string = 'canvas' + this.config_index;
        this.canvas = document.getElementById(id) as
                 HTMLCanvasElement;
        let ctx_local = this.canvas.getContext("2d");
        if (ctx_local != null) {
            this.context = ctx_local;
        } 

        this.meta_node_width = this.canvasWidth / this.param_values_info_config_specific.length;
        for (var i = 0; i < this.param_values_info_config_specific.length; i++) {
            var offset = i* this.meta_node_width;
            this.meta_node_offsets.push(offset);
        }
        this.draw();
    }

    draw(): void {
        for (var k = 0; k < this.meta_node_offsets.length - 1; k++) {
            var offset = this.meta_node_offsets[k];
            this.drawDottedLine({x:offset + this.meta_node_width, y:0},{x:offset + this.meta_node_width, y:this.canvasHeight});
        }

        // TODO: fix double dot draw
        for (var meta_node_index = 0;  meta_node_index < this.meta_node_offsets.length; meta_node_index++) {
            let config_values: BooleanList[] = []
            for (var config_param = 0; config_param < this.param_values_info_config_specific[meta_node_index].length; config_param++) {
                var ln = this.param_values_info_config_specific[meta_node_index][config_param].length;
                let is_undefined_list: boolean[] = [];
                for (let config_value of this.param_values_info_config_specific[meta_node_index][config_param]) {
                    if (config_value == undefined){
                        is_undefined_list.push(true);
                    }else{
                        is_undefined_list.push(false);
                    }
                }
                if (!(is_undefined_list.length== 1 && !is_undefined_list[0])){
                    config_values.push({booleans: is_undefined_list});
                }
                
                
            }
            if (config_values.length == 0){
                config_values.push({booleans:[true]});
            } 
            let meta_node_positions_vertical: PositionsVertical[] = this.drawDots(config_values, this.meta_node_width, this.canvasHeight, this.meta_node_offsets[meta_node_index], this.meta_node_dots_horizonzal_padding, this.meta_node_dots_horizonzal_padding);
            // } end TODO
            for (let vert_pos of meta_node_positions_vertical){
                this.dot_positions.push(vert_pos);
            }
            if (meta_node_positions_vertical.length > 0){
                for (var i = 0; i < this.dot_positions[0].positions.length; i++){
                    this.drawLines({x:0, y: i}, false, true, false);
                }
            }
        }

        // TODO: fix
        for (meta_node_index = 0;  meta_node_index < this.meta_node_offsets.length; meta_node_index++) {
            let config_values: BooleanList[] = []
            for (config_param = 0; config_param < this.param_values_info_config_specific[meta_node_index].length; config_param++) {
                ln = this.param_values_info_config_specific[meta_node_index][config_param].length;
                let is_undefined_list: boolean[] = [];
                for (let config_value of this.param_values_info_config_specific[meta_node_index][config_param]) {
                    if (config_value == undefined){
                        is_undefined_list.push(true);
                    }else{
                        is_undefined_list.push(false);
                    }
                }
                if (!(is_undefined_list.length== 1 && !is_undefined_list[0])){
                    config_values.push({booleans: is_undefined_list});
                }
                
                
            }
            if (config_values.length == 0){
                config_values.push({booleans:[false]});
            } 
            let meta_node_positions_vertical: PositionsVertical[] = this.drawDots(config_values, this.meta_node_width, this.canvasHeight, this.meta_node_offsets[meta_node_index], this.meta_node_dots_horizonzal_padding, this.meta_node_dots_horizonzal_padding);
        }
    }

    drawDots(config_values: BooleanList[], w: number, h: number, top_level_x_offset: number, padding_left = 0, padding_right = 0, top_level_y_offset = 0): PositionsVertical[] {
        let positions_vertical: PositionsVertical[] = [];
        w = w - padding_left - padding_right;
        for (var config_value_index = 0; config_value_index < config_values.length; config_value_index++) {
            var config_dot_x_pos = top_level_x_offset + padding_left + (w/ config_values.length) * (config_value_index + 0.5);  
            var no_config_values = config_values[config_value_index].booleans.length;
            let positions_for_config_param: Position[] = []
            for (var i = 0; i < no_config_values; i++) {
                var config_dot_y_offset = top_level_y_offset + (h / no_config_values) * ( i + 0.5);
                this.context.beginPath();
                this.context.arc(config_dot_x_pos, config_dot_y_offset, this.dot_radius, 0, 2 * Math.PI);
                this.context.lineWidth = this.dot_line_width;
                if (config_values[config_value_index].booleans[i]) {
                    this.context.strokeStyle = "red";
                    this.context.fillStyle = "red"; 
                }else {
                    this.context.strokeStyle = "black";
                    this.context.fillStyle = "white";   
                }
                
                this.context.fill();
                this.context.stroke();
                let pos: Position = {x: config_dot_x_pos, y: config_dot_y_offset};
                positions_for_config_param.push(pos)
            }
            positions_vertical.push({positions: positions_for_config_param});
        }
        return positions_vertical;
    }

    drawLines(dot_index: Position, left = true, right = true, hover = false): void {
        //draw left of param recursively
        let start_pos_x: Position = {x: this.dot_positions[dot_index.x].positions[dot_index.y].x, y: this.dot_positions[dot_index.x].positions[dot_index.y].y};
        if (dot_index.x > 1 && left) {
            let vert_pos_left: PositionsVertical = this.dot_positions[dot_index.x - 1]; 
            var y_dot_left_index = 0;
            for (let pos of vert_pos_left.positions) {
                this.context.beginPath();
                this.context.moveTo(start_pos_x.x, start_pos_x.y);
                this.context.lineTo(pos.x, pos.y);
                if (hover) {
                    this.context.lineWidth = this.hover_line_width;
                    this.context.strokeStyle = this.default_stroke_style;
                }else{
                    this.context.lineWidth = this.line_width;
                    this.context.strokeStyle = this.hover_line_colour;
                }
                this.context.stroke();

                if (dot_index.x > 2) {
                    this.drawLines({x: dot_index.x - 1, y:y_dot_left_index},true, false, hover);
                }
                y_dot_left_index++;
            }
        }

        if (dot_index.x < this.dot_positions.length - 1 && right) {
            let vert_pos_right: PositionsVertical = this.dot_positions[dot_index.x + 1]; 
            var y_dot_index = 0;
            for (let pos of vert_pos_right.positions) {
                this.context.beginPath();
                this.context.moveTo(start_pos_x.x, start_pos_x.y);
                this.context.lineTo(pos.x, pos.y);
                if (!hover) {
                    this.context.lineWidth = this.hover_line_width;
                    this.context.strokeStyle = this.default_stroke_style;
                }else{
                    this.context.lineWidth = this.line_width;
                    this.context.strokeStyle = this.hover_line_colour;
                }
                this.context.stroke();

                if (dot_index.x < this.dot_positions.length - 2) {
                    this.drawLines({x: dot_index.x + 1, y:y_dot_index},false, true, hover);
                }
                y_dot_index++;
            }
        }
        //draw right of param
    }

    drawDottedLine(start_pos: Position, end_pos: Position): void {
        this.context.setLineDash([4, 10])
        this.context.beginPath();
        this.context.moveTo(start_pos.x, start_pos.y);
        this.context.lineTo(end_pos.x, end_pos.y);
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